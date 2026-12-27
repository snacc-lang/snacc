# /// script
# requires-python = ">=3.12"
# dependencies = ["z3-solver"]
# ///
"""Lets the compiler improve itself: hunt in its own code, rebuild it with each find, keep what pays."""
import os, struct, subprocess, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hunt as h
import machine as m

ROOT = Path(__file__).parent.parent
WORK = Path(sys.argv[2]); SEED = Path(sys.argv[1])
SOURCE = (ROOT / 'snacc.sn').read_bytes()
NOISE = 60          # user instructions perf miscounts between identical runs
FIRST = 41          # number of the first learned instruction

P, V = {i.text: i for i in m.plain()}, lambda takes: {i.text: i for i in m.valued(takes, 0, False)}
IMM, FRAME, ABS, JUMPS = V('imm'), V('frame'), V('abs'), V('jump')
R, RC, N = frozenset('a'), frozenset('ac'), frozenset()


def base():
    """The instructions the compiler starts with, as the table in setup() encodes them, and what may be read after each."""
    k = lambda live, *code, takes='': h.Kind(code, takes, live)
    t, cmp = P['test rax, rax'], P['cmp rax, rcx']
    sets = {cc: P[f'set{cc} al; movzx eax, al'] for cc in m.CC}
    out = {1: k(R, IMM['mov eax, v'], takes='imm'), 2: k(R, *V('wide').values(), takes='wide'),
           3: k(R, FRAME['mov rax, [rbp+v]'], takes='frame'), 4: k(N, FRAME['mov [rbp+v], rax'], takes='frame'),
           5: k(R, ABS['mov rax, [v]'], takes='abs'), 6: k(N, ABS['mov [v], rax'], takes='abs'),
           7: k(N, P['push rax']), 8: k(RC, P['pop rax']), 9: k(frozenset('c'), P['mov rcx, rax']),
           10: k(R, P['mov rax, [rax]']), 11: k(R, P['movzx eax, byte [rax]']),
           12: k(N, P['mov [rax], rcx']), 13: k(N, P['mov byte [rax], cl']),
           14: k(R, t, sets['e']), 15: k(R, P['neg rax']),
           16: k(N, t, JUMPS['je v'], takes='jump'), 17: k(R, JUMPS['jmp v'], takes='jump'),
           20: k(R, *V('drop').values(), takes='drop'), 22: k(R, P['leave; ret']),
           27: k(R, P['imul rax, rcx']), 28: k(R, P['cqo; idiv rcx']), 29: k(R, P['cqo; idiv rcx; mov rax, rdx']),
           33: k(R, P['shl rax, cl']), 34: k(R, P['shr rax, cl'])}
    for n, op in ((25, 'add'), (26, 'sub'), (30, 'and'), (31, 'or'), (32, 'xor')): out[n] = k(R, P[f'{op} rax, rcx'])
    for n, cc in ((35, 'e'), (36, 'ne'), (37, 'l'), (38, 'le'), (39, 'g'), (40, 'ge')): out[n] = k(R, cmp, sets[cc])
    return out


class Table:
    """What has been learned so far."""
    def __init__(self, kinds, rules=()): self.kinds, self.rules = dict(kinds), list(rules)

    def number(self, kind):
        """An existing instruction with the same bytes that promises later code at least as much, else a new one."""
        fits = [n for n, k in self.kinds.items() if (k.hex, k.tail) == (kind.hex, kind.tail) and k.live >= kind.live
                and (k.takes == kind.takes)]
        if fits: return min(fits, key=lambda n: len(self.kinds[n].live))
        n = max(FIRST - 1, *self.kinds) + 1
        self.kinds[n] = kind
        return n

    def learn(self, find):
        t = Table(self.kinds, self.rules)
        out = [(t.number(k), pick) for k, pick in find.parts]
        if max(t.kinds) > 127: return None
        t.rules.append((find.window, find.guards, out))
        return t

    def text(self):
        c = lambda *ns: bytes(n + 40 for n in ns)
        forms = b''.join(c(n, k.tail) + k.hex.encode() + b' ' for n, k in self.kinds.items() if n >= FIRST)
        rules = b''.join(c(len(w), *w, *g, len(out), *[n for n, _ in out], *[p for _, p in out]) for w, g, out in self.rules)
        return b'// Written by search/evolve.py. Never edit by hand.\nfn learned() { teach("' + forms + b'"); learn("' + rules + b'"); }\n'


class Broken(Exception): pass


def compile(tool, source, name):
    out = WORK / name
    try: got = subprocess.run([tool], input=source, capture_output=True, timeout=5)
    except subprocess.TimeoutExpired: raise Broken('ran for 5 seconds')
    if got.returncode: raise Broken(f'exit {got.returncode}: {got.stderr[:200]!r}')
    if out.exists(): out.unlink()
    out.write_bytes(got.stdout); out.chmod(0o755)
    return out


def work(tool, source):
    (WORK / 'in').write_bytes(source)
    with open(WORK / 'in') as i, open(os.devnull, 'w') as o:
        got = subprocess.run(['taskset', '-c', '0', 'perf', 'stat', '-x,', '-e', 'cpu_core/instructions/u', tool], stdin=i, stdout=o, stderr=subprocess.PIPE)
    return int(got.stderr.split(b',')[0])


def generation(tool, table, name):
    """Build the compiler with this table by itself, check it reproduces itself, and weigh it."""
    source = SOURCE + table.text()
    one = compile(tool, source, name + '.1'); two = compile(one, source, name + '.2'); three = compile(two, source, name + '.3')
    if two.read_bytes() != three.read_bytes(): raise Broken('does not reproduce itself')
    return two, two.stat().st_size, work(two, source)


def stream(tool, table):
    """The compiler's own instructions, after every rule has run."""
    source = SOURCE + table.text()
    a, b = b'if all(1, 1, image, size) != size', b'if all(1, 1, ops, opn * 16) != opn * 16'
    assert source.count(a) == 1
    raw = subprocess.run([compile(tool, source.replace(a, b), 'dump')], input=source, capture_output=True, check=True).stdout
    return [k for k, _ in struct.iter_unpack('<qq', raw)]


def main():
    table = Table(base()); tool, size, steps = generation(SEED, table, 'start')
    history = [(0, 0, size, steps)]
    print(f'round 0: {size} bytes, {steps} instructions to compile itself', flush=True)
    seen, number = {}, 0
    with ProcessPoolExecutor() as pool:
        while True:
            number += 1; began = time.time()
            ops = stream(tool, table); count = Counter()
            for n in range(1, 5):
                for i in range(len(ops) - n + 1):
                    w = tuple(ops[i:i + n])
                    if all(k in table.kinds for k in w) and not any(table.kinds[k].code[-1].op == 'j' for k in w[:-1]): count[w] += 1
            windows = [w for w, c in count.most_common(260) if c > 2]
            todo = [w for w in windows if w not in seen]
            for w, got in zip(todo, pool.map(h.hunt, [(w, [table.kinds[k] for k in w]) for w in todo])): seen[w] = got
            finds = sorted((f for w in windows for f in seen[w]), key=lambda f: -count[f.window] * (f.saved[0] + 2 * f.saved[1]))
            kept = broken = 0; before = size, steps
            for f in finds:
                trial = table.learn(f)
                if trial is None or any(r[:2] == (f.window, f.guards) for r in table.rules): continue
                try: got, s, w = generation(tool, trial, 'trial')
                except Broken as e: broken += 1; print('  REFUSED', f.window, f.guards, [k.hex for k, _ in f.parts], e, flush=True); continue
                # One rule may trade size for work; the round as a whole may not.
                if s * w < size * (steps - NOISE) and s <= before[0] and w <= before[1] + NOISE:
                    tool = got.rename(WORK / f'best{len(trial.rules)}'); table, size, steps = trial, s, w; kept += 1
            history.append((number, kept, size, steps))
            print(f'round {number}: {len(todo)} windows, {len(finds)} proven finds, {broken} refused, kept {kept}: {size} bytes, {steps} instructions ({time.time() - began:.0f} s)', flush=True)
            (ROOT / 'learned.sn').write_bytes(table.text())
            if not kept: break
    for w, g, out in table.rules:
        show = lambda n: ' / '.join(i.text for i in table.kinds[n].code)
        print('  ', ' | '.join(map(show, w)), g, ' ==> ', ' | '.join(f'{show(n)}<{p}>' for n, p in out))
    print('tool:', tool)


if __name__ == '__main__': main()
