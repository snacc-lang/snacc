# /// script
# requires-python = ">=3.12"
# dependencies = ["z3-solver"]
# ///
"""Lets the compiler improve itself: hunt in its own code, rebuild it with what was found, keep what pays.
`uv run search/evolve.py bin/snacc /tmp/work` writes compiler/learned.sn."""
import os, subprocess, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import contract
import hunt as h
import machine as m
sys.path.insert(0, str(Path(__file__).parent.parent / 'tests'))
import native

ROOT = Path(__file__).parent.parent
FILES = native.sources()
FORMS = contract.numbers(FILES)
FIRST, LAST = 110, 215          # numbers for learned instructions: each has to fit in a byte, 40 too high
WINDOWS, BATCH = 400, 24        # windows looked at in a round, and finds tried together
SECONDS = int(os.environ.get('SECONDS', 3600))
WORKERS = int(os.environ.get('WORKERS', 6))
EVENT = os.environ.get('EVENT', '{}:u')
# What the value after an instruction is.
TAKES = dict(imm='imm', set_other='imm', wide='wide', load='abs', store='abs', drop='drop', reserve='reserve', jump='jump', jump_zero='jump', jump_outside='jump',
    add_checked='jump', subtract_checked='jump', multiply_checked='jump', negate_checked='jump', get_at='off', plus='off', push_at='off', pop_at='off',
    byte_at='off', compare_at='off', other_at='off', scale='off', put_through='off', put_byte_through='off', put_at='off', put_byte_at='off',
    **dict.fromkeys(('get', 'set', 'frame_address', 'get_other', 'push_frame', 'pop_frame', 'compare_frame', 'clear_frame'), 'frame'),
    **{name: 'reg' for name in contract.LIVE if 'register' in name})


def read(code, takes):
    """The instructions that these bytes are, the last one with its value."""
    ends = [i for i in m.valued(takes, 0)] if takes else []
    def go(rest):
        if not rest: return () if not takes else None
        for i in ends:
            if i.code == rest: return (i,)
        for i in m.plain():
            if rest.startswith(i.code):
                more = go(rest[len(i.code):])
                if more is not None: return (i, *more)
    return go(code)


def base():
    """What the compiler starts with, read from its own table, and what may be used after each."""
    out = {}
    for name, live in contract.LIVE.items():
        number, code, _ = FORMS[name]; got = read(bytes.fromhex(code), TAKES.get(name, ''))
        if got is None: print(f'the model does not know {name}: {code}')
        else: out[number] = h.Kind(got, TAKES.get(name, ''), live)
    return out


def quoted(raw):
    """Bytes as a text of snacc."""
    return '"' + ''.join(chr(c) if 32 <= c < 127 and chr(c) not in '"\\{}' else f'\\x{c:02X}' for c in raw) + '"'


class Table:
    """What has been learned so far."""
    def __init__(self, kinds, rules=()): self.kinds, self.rules = dict(kinds), list(rules)

    def number(self, kind):
        """An existing instruction with the same bytes that promises later code at least as much, else a new one."""
        fits = [n for n, k in self.kinds.items() if (k.hex, k.tail) == (kind.hex, kind.tail) and k.live >= kind.live and k.takes == kind.takes]
        if fits: return min(fits, key=lambda n: len(self.kinds[n].live))
        n = max(FIRST - 1, *self.kinds) + 1
        self.kinds[n] = kind
        return n

    def learn(self, finds):
        t = Table(self.kinds, self.rules)
        for f in finds:
            if any(r[:2] == (f.window, f.guards) for r in t.rules): continue
            new = Table(t.kinds, t.rules); out = [(new.number(k), pick) for k, pick in f.parts]
            if max(new.kinds) > LAST: continue
            new.rules.append((f.window, f.guards, out)); t = new
        return t

    def text(self):
        c = lambda *ns: bytes(n + 40 for n in ns)
        forms = b''.join(c(n, k.tail) + k.hex.encode() + b' ' for n, k in self.kinds.items() if n >= FIRST)
        rules = b''.join(c(len(w), *w, *g, len(out), *[n for n, _ in out], *[p for _, p in out]) for w, g, out in self.rules)
        return f'// Written by search/evolve.py. Never edit by hand.\nforms = {quoted(forms)}\nrules = {quoted(rules)}\n'


class Broken(Exception): pass


def source(table, main=None): return native.bundle({**FILES, 'learned': table.text(), 'main': main or FILES['main']})
def compile(tool, given, name):
    out = WORK / name
    try: got = subprocess.run([tool], input=given, capture_output=True, timeout=20)
    except subprocess.TimeoutExpired: raise Broken('ran for 20 seconds')
    if got.returncode: raise Broken(f'exit {got.returncode}: {got.stderr[:200]!r}')
    if out.exists(): out.unlink()
    out.write_bytes(got.stdout); out.chmod(0o755)
    return out


def weigh(tool, given):
    """Instructions, and the least cycles of several runs. The work is always the same: compiling the compiler without anything learned."""
    (WORK / 'in').write_bytes(given); best = None
    for _ in range(7):
        with open(WORK / 'in') as i, open(os.devnull, 'w') as o:
            got = subprocess.run(['taskset', '-c', '1', 'perf', 'stat', '-x,', '-e', EVENT.format('cycles') + ',' + EVENT.format('instructions'), tool], stdin=i, stdout=o, stderr=subprocess.PIPE, text=True)
        cycles, steps = (int(l.split(',')[0]) for l in got.stderr.strip().split('\n')[-2:]); best = min(best or cycles, cycles)
    return steps, best


def generation(tool, table, name):
    """Build the compiler with this table by itself, check it reproduces itself, and weigh it."""
    given = source(table)
    one = compile(tool, given, name + '.1'); two = compile(one, given, name + '.2'); three = compile(two, given, name + '.3')
    if two.read_bytes() != three.read_bytes(): raise Broken('does not reproduce itself')
    # The same work for every generation, so that a larger table does not count as slower code.
    return two, two.stat().st_size, *weigh(two, PLAIN)


def stream(tool, table):
    """The compiler's own instructions, after every rule has run."""
    old = '    system.out.write(&generator.code.image)\n'; assert FILES['main'].count(old) == 1
    dump = '    loop k in &generator.code.kinds { system.out.print("{k} ") }\n'
    main = FILES['main'].replace(old, dump)
    raw = subprocess.run([compile(tool, source(table, main), 'dump')], input=source(table), capture_output=True, check=True).stdout
    return [int(k) for k in raw.split()]


def main():
    began = time.time(); table = Table(base()); start = tool, size, steps, cycles = generation(SEED, table, 'start')
    print(f'{len(table.kinds)} of {len(FORMS)} instructions known. start: {size} bytes, {steps} instructions, {cycles} cycles', flush=True)
    seen, number = {}, 0

    def keep(finds):
        """Tries finds together. When that breaks something or does not pay, tries each half."""
        nonlocal table, tool, size, steps, cycles
        trial = table.learn(finds)
        if len(trial.rules) == len(table.rules): return 0
        try:
            got, s, i, c = generation(tool, trial, 'trial')
            # Bytes and instructions are exact, and cycles are not: they only catch what is far worse than it looks.
            pays = s * i < size * steps and s * c < size * cycles * 1.01
        except Broken as e:
            pays = False
            if len(finds) == 1: print('  REFUSED', finds[0].window, finds[0].guards, [k.hex for k, _ in finds[0].parts], e, flush=True)
        if pays:
            tool = got.rename(WORK / f'best{len(trial.rules)}'); print(f'  {len(trial.rules)} rules, {s} bytes, {c} cycles, {time.time() - began:.0f} s', flush=True); (WORK / 'learned.sn').write_text(trial.text()); added = len(trial.rules) - len(table.rules); table, size, steps, cycles = trial, s, i, min(c, cycles); return added
        if len(finds) == 1: return 0
        half = len(finds) // 2
        return keep(finds[:half]) + keep(finds[half:])

    with ProcessPoolExecutor(WORKERS) as pool:
        while time.time() - began < SECONDS:
            number += 1; ops = stream(tool, table); count = Counter(); at = time.time()
            ends = {n for n, k in table.kinds.items() if k.code[-1].op == 'j'}
            for n in range(1, 5):
                for i in range(len(ops) - n + 1):
                    w = tuple(ops[i:i + n])
                    if all(k in table.kinds for k in w) and not any(k in ends for k in w[:-1]): count[w] += 1
            windows = [w for w, _ in sorted(count.items(), key=lambda x: -x[1] * len(x[0])) if count[w] > 3][:WINDOWS]
            todo = [w for w in windows if w not in seen]
            for w, got in zip(todo, pool.map(h.hunt, [(w, [table.kinds[k] for k in w]) for w in todo])): seen[w] = got
            finds = sorted((f for w in windows for f in seen[w]), key=lambda f: -count[f.window] * (f.saved[0] + 2 * f.saved[1]))
            hunted = time.time() - at; print(f'round {number}: {len(todo)} windows in {hunted:.0f} s, {len(finds)} proven finds', flush=True); kept = sum(keep(finds[i:i + BATCH]) for i in range(0, len(finds), BATCH))
            print(f'round {number}: kept {kept}: {size} bytes, {steps} instructions, {cycles} cycles ({time.time() - began:.0f} s)', flush=True)
            (WORK / 'learned.sn').write_text(table.text())
            if not kept: break
    show = lambda n: ' / '.join(i.text for i in table.kinds[n].code)
    for w, g, out in table.rules: print('  ', ' | '.join(map(show, w)), g, ' ==> ', ' | '.join(f'{show(n)}<{p}>' for n, p in out))
    print(f'{start[1]} to {size} bytes, {start[2]} to {steps} instructions, {start[3]} to {cycles} cycles. {tool}')


if __name__ == '__main__':
    SEED, WORK = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True)
    PLAIN = source(Table({}))
    main()
