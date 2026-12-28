# /// script
# requires-python = ">=3.12"
# dependencies = ["z3-solver"]
# ///
"""Lets the compiler improve itself: hunt in its own code, rebuild it with what was found, keep what pays.
`uv run search/evolve.py bin/snacc /tmp/work` writes compiler/learned.sn."""
import os, subprocess, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path
import contract
import hunt as h
import machine as m
sys.path.insert(0, str(Path(__file__).parent.parent / 'tests'))
import native

ROOT = Path(__file__).parent.parent
FILES = native.sources()
FORMS = contract.numbers(FILES)
LABEL = FORMS['label'][0]
FIRST, LAST = 110, 215          # numbers for learned instructions: each has to fit in a byte, 40 too high
WINDOWS = 1500                  # looked at in a round
LOOPS = 6                       # how often the instructions of a small program count, which spends its time in a few loops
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
    """What has been learned so far. A later rule is tried before an earlier one, as in x86.sn."""
    def __init__(self, kinds, rules=()): self.kinds, self.rules = dict(kinds), list(rules)

    def number(self, kind):
        """An existing instruction with the same bytes that promises later code at least as much, else a new one."""
        fits = [n for n, k in self.kinds.items() if (k.hex, k.tail) == (kind.hex, kind.tail) and k.live >= kind.live and k.takes == kind.takes]
        if fits: return min(fits, key=lambda n: len(self.kinds[n].live))
        n = max(FIRST - 1, *self.kinds) + 1
        self.kinds[n] = kind
        return n

    def learn(self, finds):
        t = Table(self.kinds, self.rules); known = {(r.window, r.guards) for r in t.rules}
        # The best stands last, and so comes first.
        for f in reversed(finds):
            if (f.window, f.guards) in known: continue
            known.add((f.window, f.guards)); t.rules.append(Rule(f.window, f.guards, tuple(t.number(k) for k, _ in f.parts), tuple(p for _, p in f.parts), f.saved))
        return t

    def only(self, rules):
        """The same with these rules alone, and with numbers for nothing else."""
        t = Table({n: k for n, k in self.kinds.items() if n < FIRST}); new = {n: n for n in t.kinds}
        for r in rules:
            for n in (*r.out, *r.window):
                if n not in new: new[n] = max(FIRST - 1, *t.kinds) + 1; t.kinds[new[n]] = self.kinds[n]
        t.rules = [replace(r, window=tuple(new[n] for n in r.window), out=tuple(new[n] for n in r.out)) for r in rules]
        return t

    def settle(self, ops):
        """What x86.sn makes of these instructions, and how often each rule was used."""
        ends = {n for n, k in self.kinds.items() if k.code and k.code[-1].op in ('jmp', 'ret')}; by = {}; used = Counter(); kinds, values = [], []; ended = False
        for i, r in enumerate(self.rules): by.setdefault(r.window[-1], []).insert(0, (i, r, len(r.window)))
        def add(kind, value):
            nonlocal ended
            if ended and kind != LABEL: return
            ended = kind in ends; kinds.append(kind); values.append(value)
            for i, r, n in by.get(kind, ()):
                if len(kinds) < n or tuple(kinds[-n:]) != r.window: continue
                old = values[-n:]
                if any(g == h.ZERO and v != 0 or g == h.SAME and v != old[j - 1] for j, (g, v) in enumerate(zip(r.guards, old))): continue
                used[i] += 1; del kinds[-n:], values[-n:]; ended = False
                for k, p in zip(r.out, r.picks): add(k, old[p])
                return
        for k, v in ops: add(k, v)
        return kinds, used

    def paying(self, ops):
        """Drops what does not earn its own bytes, until everything left does and there are numbers for it."""
        t, floor = self, 0
        while True:
            _, used = t.settle(ops)
            gain = [used[i] * (r.saved[0] + r.saved[1] / 2 + r.saved[2] / 2) - 2 * len(r.window) - 2 * len(r.out) - 2 for i, r in enumerate(t.rules)]
            left = [r for r, g in zip(t.rules, gain) if g > floor]; smaller = t.only(left)
            if len(left) == len(t.rules):
                if max(t.kinds) <= LAST: return t
                floor = max(floor, sorted(gain)[len(gain) // 50])
            t = smaller

    def text(self):
        c = lambda *ns: bytes(n + 40 for n in ns)
        forms = b''.join(c(n, k.tail) + k.hex.encode() + b' ' for n, k in self.kinds.items() if n >= FIRST)
        rules = b''.join(c(len(r.window), *r.window, *r.guards, len(r.out), *r.out, *r.picks) for r in self.rules)
        return f'// Written by search/evolve.py. Never edit by hand.\nforms = {quoted(forms)}\nrules = {quoted(rules)}\n'


@dataclass(frozen=True)
class Rule:
    window: tuple
    guards: tuple
    out: tuple
    picks: tuple        # which instruction's value each of them takes
    saved: tuple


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


def stream(tool):
    """The instructions of the compiler and of the programs in bench/ with their values, before any rule."""
    old = '    system.out.write(&generator.code.image)\n'; assert FILES['main'].count(old) == 1
    main = FILES['main'].replace(old, '    loop k in 0..generator.code.kinds.size() { system.out.print("{generator.code.kinds[k]} {generator.code.values[k]} ") }\n')
    dump = compile(tool, source(Table({}), main), 'dump'); out = []
    for given, times in ((PLAIN, 1), *((native.bundle({'main': p.read_text()}), LOOPS) for p in sorted((ROOT / 'bench').glob('*.sn')))):
        raw = subprocess.run([dump], input=given, capture_output=True, check=True).stdout.split()
        out += list(zip(map(int, raw[::2]), map(int, raw[1::2]))) * times
    return out


def windows(kinds, table):
    """The most common stretches that a rule could replace."""
    count = Counter(); ends = {n for n, k in table.kinds.items() if k.code[-1].op == 'j'}
    for n in range(1, 5):
        for i in range(len(kinds) - n + 1):
            w = tuple(kinds[i:i + n])
            if all(k in table.kinds for k in w) and not any(k in ends for k in w[:-1]): count[w] += 1
    return [w for w, c in sorted(count.items(), key=lambda x: -x[1] * len(x[0])) if c > 3][:WINDOWS], count


def main():
    began = time.time(); table = Table(base()); start = tool, size, steps, cycles = generation(SEED, table, 'start'); ops = stream(tool)
    say = lambda what: print(f'{time.time() - began:5.0f} s  {what}', flush=True)
    say(f'{len(table.kinds)} of {len(FORMS)} instructions known, {len(ops)} in use. start: {size} bytes, {steps} instructions, {cycles} cycles')
    seen, number = {}, 0
    with ProcessPoolExecutor(WORKERS) as pool:
        while time.time() - began < SECONDS:
            number += 1; kinds, _ = table.settle(ops); some, count = windows(kinds, table); what = {w: tuple(table.kinds[k] for k in w) for w in some}
            todo = [w for w in some if what[w] not in seen]
            for w, got in zip(todo, pool.map(h.hunt, [(w, list(what[w])) for w in todo], chunksize=4)): seen[what[w]] = got
            finds = sorted((replace(f, window=w) for w in some for f in seen[what[w]]), key=lambda f: -count[f.window] * (f.saved[0] + 2 * f.saved[1]))
            trial = table.learn(finds).paying(ops)
            say(f'round {number}: {len(todo)} new windows, {len(finds)} proven finds, {len(trial.rules)} rules pay')
            try: got, s, i, c = generation(tool, trial, 'trial')
            except Broken as e: sys.exit(f'a proven rule breaks the compiler: {e}. The table is in {(WORK / "broken.sn")}' if (WORK / 'broken.sn').write_text(trial.text()) else '')
            if s * i >= size * steps * 0.9995: say(f'  {s} bytes, {i} instructions, {c} cycles: no better'); break
            table, size, steps, cycles, tool = trial, s, i, c, got.rename(WORK / f'best{number}'); (WORK / 'learned.sn').write_text(table.text())
            say(f'  {size} bytes, {steps} instructions, {cycles} cycles')
    show = lambda n: ' / '.join(i.text for i in table.kinds[n].code); _, used = table.settle(ops)
    for i, r in enumerate(table.rules): print(f'{used[i]:6}', ' | '.join(map(show, r.window)), r.guards, ' ==> ', ' | '.join(f'{show(n)}<{p}>' for n, p in zip(r.out, r.picks)))
    print(f'{start[1]} to {size} bytes, {start[2]} to {steps} instructions, {start[3]} to {cycles} cycles. {tool}')


if __name__ == '__main__':
    SEED, WORK = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True)
    PLAIN = source(Table({}))
    main()
