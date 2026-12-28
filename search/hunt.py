"""Finds cheaper equivalents for a window of instructions: tested on concrete states, then proven."""
from dataclasses import dataclass, replace
from itertools import product
import random
import z3
import machine as m
from machine import A, C, SP, BP, S, F, O, CTL, LOG, TOP, USED, FOUR, ONE

ANY, BYTE, ZERO, SAME = range(4)


@dataclass(frozen=True)
class Kind:
    code: tuple         # machine instructions, only the last one takes the value
    takes: str          # what the value is: '', imm, off (may be negative), wide, frame, abs, drop, reserve, jump
    live: frozenset     # what later code may still read: a, c, f

    @property
    def tail(self): return self.code[-1].tail if self.code else 0
    @property
    def hex(self): return b''.join(i.code for i in self.code).hex().upper()


@dataclass(frozen=True)
class Find:
    window: tuple
    guards: tuple
    parts: tuple        # (Kind, index of the instruction whose value it takes)
    saved: tuple        # bytes, instructions, memory accesses


def cost(code): return sum(i.size for i in code), sum(i.count for i in code), sum(i.touch for i in code)


def bind(kinds):
    return [replace(i, slot=n if i.tail else -1) for n, k in enumerate(kinds) for i in k.code]


def values(kinds, guards, rng):
    out = []
    for k, g in zip(kinds, guards):
        short = g == BYTE
        if g == SAME: v = out[-1]
        elif g == ZERO: v = 0
        elif k.takes == 'frame': v = (rng.choice([-8 * rng.randint(1, 16), 8 * rng.randint(2, 15)]) if short else -8 * rng.randint(17, 28)) & m.M
        elif k.takes in ('drop', 'reserve'): v = 8 * rng.randint(1, 15) if short else 8 * rng.randint(16, 90)
        elif k.takes == 'reg': v = rng.randrange(m.REGISTERS)
        elif k.takes == 'wide': v = rng.getrandbits(64)
        elif k.takes == 'off': v = (rng.choice([-8, 1, 8, 16, 24, 40, 64, -16]) if short else rng.choice([-4096, 136, 256, 1024, 40000])) & m.M
        elif short: v = rng.choice([1, 2, 3, 8, 63, 64, 127, rng.randint(0, 127)])
        else: v = rng.choice([rng.randint(128, 2**31 - 1), 2**31 - 1, 0x401000 + rng.randint(0, 4096)])
        out.append(v)
    return out


def begin(rng):
    word = lambda: rng.choice([rng.getrandbits(64), rng.getrandbits(31), rng.randint(0, 200), m.M - rng.randint(0, 200)])
    sp = 0x7FFF00000000 + 8 * rng.randint(0, 999)
    return [word(), word(), sp, sp + 8 * 40, None, (word(), word()), None, None, (), 0, ()]


def returned(s): return s[CTL] is not None and isinstance(s[CTL][0], str)


def run(D, s, code, vals):
    for i in code:
        s = m.step(D, s, i, vals)
        if s is None or s[CTL] is not None and (s[CTL][0] is True or returned(s)): return s
    return s


def written(M):
    while M: yield M[1]; M = M[0]


FLAGS = ('e', 'l', 'b')


def same(x, y, live):
    """Concrete states agree on everything later code can see."""
    if x[CTL] != y[CTL] or x[LOG] != y[LOG]: return False
    ret = returned(x)
    if ('a' in live or ret) and x[A] != y[A]: return False
    if not ret and x[SP] != y[SP]: return False
    if 'c' in live and x[C] != y[C]: return False
    if 'f' in live:
        # What the old code left unknown nobody can rely on.
        if x[F] is None and x[O] is None: return False
        if x[F] is not None and (y[F] is None or any(m.test(m.Ints, cc, x) != m.test(m.Ints, cc, y) for cc in FLAGS)): return False
        if x[O] is not None and x[O] != y[O]: return False
    floor = x[BP] if ret else x[SP]
    return all(m.Ints.load(x[S], a) == m.Ints.load(y[S], a) for a in {*written(x[S]), *written(y[S])} if a >= floor or a < floor - BELOW)


BELOW = 4096        # how far under the stack a window may have written. Nothing else lives there.


def prove(kinds, guards, old, new, live):
    B = lambda n: z3.BitVec(n, 64)
    sp, bp = B('sp'), B('bp')
    begin = [B('a'), B('c'), sp, bp, z3.Array('S', z3.BitVecSort(64), z3.BitVecSort(64)), (B('f'), B('g')), None, None, (), 0, ()]
    vals, pre = [], [sp & 7 == 0, bp & 7 == 0, z3.UGE(sp, 1 << 33), z3.ULE(sp, bp), z3.ULE(bp, 1 << 47), z3.ULE(bp - sp, 1 << 40)]
    pops = sum(i.op in ('pop', 'popm') for i in old)
    for n, (k, g) in enumerate(zip(kinds, guards)):
        v = B(f'v{n}'); vals.append(v)
        if g == BYTE: pre.append(v == m.Terms.sext(v, 8))
        if g == ZERO: pre.append(v == 0)
        if g == SAME: pre.append(v == vals[-2])
        if k.takes in ('imm', 'abs'): pre += [v >= 0, v < 1 << 31]
        if k.takes == 'reg': pre += [z3.ULT(v, m.REGISTERS)]
        if k.takes == 'off': pre.append(v == m.Terms.sext(v, 32))
        if k.takes in ('drop', 'reserve'): pre += [v >= 8, v < 1 << 20, v & 7 == 0]
        if k.takes == 'frame':
            # Locals and parameters lie above every temporary the window touches.
            pre += [v == m.Terms.sext(v, 32), v & 7 == 0, z3.UGE(bp + v, sp + 8 * pops), z3.ULE(bp + v, 1 << 48)]
    x, y = run(m.Terms, begin, old, vals), run(m.Terms, begin, new, vals)
    if x is None or y is None or (x[CTL] is None) != (y[CTL] is None) or len(x[LOG]) != len(y[LOG]): return False
    ret = returned(x)
    # What the old code does is known to be right: whole words are aligned, and no pointer goes under the stack.
    for addr, whole, low in x[USED]:
        pre.append(z3.ULT(addr, m.FILE))
        if whole: pre.append(addr & 7 == 0)
        if low is not None: pre.append(z3.Or(z3.UGE(addr, low), z3.ULT(addr, sp - BELOW)))
    goal = [addr & 7 == 0 for addr, whole, _ in y[USED] if whole] + [z3.ULT(addr, m.FILE) for addr, _, _ in y[USED]]
    goal += [p == q for a, b in zip(x[LOG], y[LOG]) for p, q in zip(a, b)]
    if x[CTL] is not None:
        if x[CTL][1] != y[CTL][1] or ret != returned(y): return False
        if not ret: goal.append(z3.BoolVal(True) if x[CTL][0] is True and y[CTL][0] is True else x[CTL][0] == y[CTL][0])
    if 'a' in live or ret: goal.append(x[A] == y[A])
    if 'c' in live: goal.append(x[C] == y[C])
    if 'f' in live:
        if x[F] is None and x[O] is None or x[F] is not None and y[F] is None or x[O] is not None and y[O] is None: return False
        if x[F] is not None: goal += [m.test(m.Terms, cc, x) == m.test(m.Terms, cc, y) for cc in FLAGS]
        if x[O] is not None: goal.append(x[O] == y[O])
    if not ret: goal.append(x[SP] == y[SP])
    k = B('k')
    floor = bp if ret else x[SP]
    pre += [k & 7 == 0, z3.Or(z3.UGE(k, floor), z3.ULT(k, sp - BELOW))]
    goal.append(z3.Select(x[S], k) == z3.Select(y[S], k))
    solver = z3.Solver(); solver.set('timeout', 4000)
    solver.add(*pre, z3.Not(z3.And(*goal)))
    return solver.check() == z3.unsat


def split(code, kinds, live):
    """Cut a sequence into instructions of the compiler's own list, or None if it takes more than two."""
    cuts, part = [], []
    for i in code:
        part.append(i)
        if i.tail: cuts.append(part); part = []
    if part: cuts.append(part)
    if len(cuts) > 2: return None
    out = []
    for n, part in enumerate(cuts):
        after = set(live)
        for i in reversed([i for p in cuts[n + 1:] for i in p]): after = after - i.writes | i.reads
        slot = part[-1].slot
        # What a value is follows from the instruction that brought it.
        takes = '' if slot < 0 else kinds[slot].takes
        out.append((Kind(tuple(replace(i, slot=-1) for i in part), takes, frozenset(after)), max(slot, 0)))
    return tuple(out)


PLAIN = list(m.plain())


def effects(i):
    """What an instruction can put right: a, c, the stack pointer, memory, or where control goes."""
    out = set(i.writes) & {'a', 'c'}
    if i.op in ('push', 'pop', 'popm', 'drop', 'reserve'): out.add('s')
    if i.op in ('push', 'popm', 'store', 'storeb'): out.add('m')
    if i.op in ('j', 'jmp', 'ret'): out.add('t')
    return frozenset(out)


def lacking(s, goal, live):
    """What still has to be put right to get to the goal, and how many words of memory."""
    out, ret = set(), returned(goal)
    if s[CTL] != goal[CTL]: out.add('t')
    if ('a' in live or ret) and s[A] != goal[A]: out.add('a')
    if 'c' in live and not ret and s[C] != goal[C]: out.add('c')
    if not ret and s[SP] != goal[SP]: out.add('s')
    floor = goal[BP] if ret else goal[SP]
    words = sum(m.Ints.load(s[S], a) != m.Ints.load(goal[S], a) for a in {*written(s[S]), *written(goal[S])} if a >= floor)
    if words: out.add('m')
    return out, words


def key(s, flags):
    """Two states with the same key behave the same from here on."""
    words = frozenset((a, w) for a in set(written(s[S])) if (w := m.Ints.load(s[S], a)) != m.slot(a))
    return s[A], s[C], s[SP], s[CTL], s[LOG], words, *((s[F], s[O]) if flags else ())


def hunt(job):
    """The best proven replacements of one window, for every guard worth having."""
    ids, kinds = job
    halts = [n for n, k in enumerate(kinds) if k.code and k.code[-1].op in ('jmp', 'ret')]
    if halts and halts[0] < len(kinds) - 1:
        keep = kinds[:halts[0] + 1]
        saved = tuple(a - b for a, b in zip(cost(bind(kinds)), cost(bind(keep))))
        return [Find(ids, (ANY,) * len(ids), tuple((k, n) for n, k in enumerate(keep)), saved)] if len(keep) < 3 else []
    old, live = bind(kinds), kinds[-1].live
    if halts: live = frozenset(live | {'a'}) if kinds[-1].code[-1].op == 'ret' else live
    budget = cost(old)
    ops = {i.op for i in old} | {'mov', 'zero', 'test', 'cmp', 'push', 'pop', 'popm', 'lea', 'store'}
    if ops & {'set'}: ops |= {'j'}
    if 'loadb' not in ops: ops -= {'loadb'}
    choice = []
    for n, k in enumerate(kinds):
        c = [ANY]
        if k.takes in ('imm', 'off', 'frame', 'drop', 'reserve'): c.append(BYTE)
        if k.takes in ('imm', 'off'): c.append(ZERO)
        if n and k.takes in ('frame', 'abs', 'reg') and kinds[n - 1].takes == k.takes: c.append(SAME)
        choice.append(c)
    finds, bars, does = [], {}, {}
    for guards in product(*choice):
        if sum(g in (ZERO, SAME) for g in guards) > 1: continue
        # A guard has to beat every looser rule already found.
        bar = min([budget] + [b for g, b in bars.items() if all(p in (ANY, q) for p, q in zip(g, guards))], key=sum)
        rng = random.Random(7)
        tests = [(begin(rng), values(kinds, guards, rng)) for _ in range(24)]
        # The first one tells states apart, so nothing in it is small by chance.
        tests[0][0][A], tests[0][0][C], tests[0][0][F] = rng.getrandbits(64), rng.getrandbits(64), (rng.getrandbits(64), rng.getrandbits(64))
        goals = [run(m.Ints, s, old, v) for s, v in tests]
        if any(g is None for g in goals): continue
        pool = [i for i in PLAIN if i.op in ops]
        for n, (k, g) in enumerate(zip(kinds, guards)):
            if k.takes and g not in (ZERO, SAME): pool += [i for i in m.valued(k.takes, n, g == BYTE) if i.op in ops]
        s0, v0 = tests[0]
        flags = 'f' in live or 'j' in ops or 'set' in ops
        for i in pool: does.setdefault(i, effects(i))
        found, level, seen = [], [(s0, (), (0, 0, 0), 0)], {}
        if all(same(s, g, live) for (s, _), g in zip(tests, goals)): found.append((0, 0, (), (0, 0, 0)))
        for left in (2, 1, 0):
            following = {}
            for s, code, spent, slots in level:
                lacks, words = lacking(s, goals[0], live)
                if words > left + 1: continue
                for i in pool:
                    # The last instruction has to put right everything that is left.
                    if not left and not lacks <= does[i]: continue
                    now = (spent[0] + i.size, spent[1] + i.count, spent[2] + i.touch)
                    if now[0] > bar[0] or now[1] > bar[1] or now[2] > bar[2] or now == bar: continue
                    t = m.step(m.Ints, s, i, v0)
                    if t is None: continue
                    longer = (*code, i)
                    if same(t, goals[0], live):
                        if all((e := run(m.Ints, u, longer, v)) is not None and same(e, g, live) for (u, v), g in zip(tests[1:], goals[1:])):
                            found.append((sum(now), len(found), longer, now)); continue
                    if not left or t[CTL] is not None or slots + (i.tail > 0) == 2: continue
                    k = key(t, flags), slots + (i.tail > 0)
                    if sum(now) < sum(seen.get(k, (1 << 30,))): seen[k] = now; following[k] = (t, longer, now, slots + (i.tail > 0))
            level = list(following.values())
        kept = 0
        for _, _, code, spent in sorted(found, key=lambda f: f[:2])[:12]:
            parts = split(code, kinds, live)
            if parts is None or not prove(kinds, guards, old, code, live): continue
            finds.append(Find(ids, guards, parts, tuple(a - b for a, b in zip(budget, spent))))
            bars.setdefault(guards, spent)
            kept += 1
            if kept == 2: break
    return finds
