"""The slice of x86-64 the search knows, with one meaning shared by the tester and the prover."""
from dataclasses import dataclass, replace
from functools import lru_cache
import z3

M = (1 << 64) - 1
NOTHING, FOUR, EIGHT, JUMP, MARK, ONE = range(6)
SECOND, THIRD, FOURTH = 8, 9, 10      # a register in the last byte, and how far from the end its highest bit stands
WIDTH = {NOTHING: 0, FOUR: 4, EIGHT: 8, JUMP: 4, MARK: 0, ONE: 1, SECOND: 0, THIRD: 0, FOURTH: 0}
# Registers that last over calls stand in memory where no program can reach: an access there would fault.
FILE, REGISTERS = 1 << 62, 5
CC = {'e': 4, 'ne': 5, 'l': 12, 'ge': 13, 'le': 14, 'g': 15}          # those a `set` may use
JUMPS = CC | {'o': 0, 'b': 2, 'ae': 3, 'be': 6, 'a': 7}
ALU = {'add': 0, 'or': 1, 'and': 4, 'sub': 5, 'xor': 6, 'cmp': 7}
REG = {'a': 0, 'c': 1}


@dataclass(frozen=True)
class Ins:
    op: str
    code: bytes
    text: str
    dst: str = ''
    src: str = ''       # a register, 'imm' or 'mem'
    mem: str = ''       # frame, abs, ind, sib, sib8, disp
    base: str = ''
    cc: str = ''
    tail: int = NOTHING
    slot: int = -1      # which instruction of the window supplies the value
    count: int = 1
    touch: int = 0
    reads: frozenset = frozenset()
    writes: frozenset = frozenset()

    @property
    def size(self): return len(self.code) + WIDTH[self.tail]


def mix(x):
    x = (x ^ (x >> 31)) * 0x9E3779B97F4A7C15 & M
    x = (x ^ (x >> 29)) * 0xBF58476D1CE4E5B9 & M
    return x ^ (x >> 32)


@lru_cache(None)
def fresh(addr): return mix(addr + 77) & 255


@lru_cache(None)
def slot(addr): return mix(addr + 12345)


def signed(x): return x - (1 << 64) if x >> 63 else x


class Ints:
    """Concrete 64-bit words. There is one memory of aligned words, a chain of writes over a random background."""
    wrap = staticmethod(lambda x: x & M)
    sext = staticmethod(lambda x, n: ((x & (1 << n) - 1) ^ (1 << n - 1)) - (1 << n - 1) & M)
    zext = staticmethod(lambda x, n: x & (1 << n) - 1)
    shl = staticmethod(lambda a, b: a << (b & 63) & M)
    shr = staticmethod(lambda a, b: a >> (b & 63))
    bit = staticmethod(int)
    eq = staticmethod(lambda a, b: a == b)
    lt = staticmethod(lambda a, b: (a ^ 1 << 63) < (b ^ 1 << 63))
    no = staticmethod(lambda a: not a)
    low = staticmethod(lambda a, b: a < b)
    either = staticmethod(lambda a, b: a or b)
    overflow = staticmethod(lambda op, a, b: not -(1 << 63) <= {'add': int.__add__, 'sub': int.__sub__, 'imul': int.__mul__}[op](signed(a), signed(b)) < 1 << 63)
    quo = staticmethod(lambda a, b: mix(a ^ mix(b)))
    rem = staticmethod(lambda a, b: mix(a ^ mix(b + 1)))

    @staticmethod
    def store(S, a, v): return (S, a & ~7, v)

    @staticmethod
    def load(S, a):
        a &= ~7
        while S:
            if S[1] == a: return S[2]
            S = S[0]
        return slot(a)

    @classmethod
    def byte(cls, S, a): return cls.load(S, a) >> 8 * (a & 7) & 255

    @classmethod
    def put_byte(cls, S, a, v): n = 8 * (a & 7); return cls.store(S, a, cls.load(S, a) & ~(255 << n) & M | (v & 255) << n)


QUO = z3.Function('quo', *[z3.BitVecSort(64)] * 3)
REM = z3.Function('rem', *[z3.BitVecSort(64)] * 3)


class Terms:
    """The same operations on solver terms."""
    wrap = staticmethod(lambda x: x)
    sext = staticmethod(lambda x, n: z3.SignExt(64 - n, z3.Extract(n - 1, 0, x)))
    zext = staticmethod(lambda x, n: z3.ZeroExt(64 - n, z3.Extract(n - 1, 0, x)))
    shl = staticmethod(lambda a, b: a << (b & 63))
    shr = staticmethod(lambda a, b: z3.LShR(a, b & 63))
    bit = staticmethod(lambda b: z3.If(b, z3.BitVecVal(1, 64), z3.BitVecVal(0, 64)))
    eq = staticmethod(lambda a, b: a == b)
    lt = staticmethod(lambda a, b: a < b)
    low = staticmethod(z3.ULT)
    either = staticmethod(z3.Or)
    no = staticmethod(z3.Not)

    @staticmethod
    def overflow(op, a, b):
        if op == 'add': return z3.Not(z3.And(z3.BVAddNoOverflow(a, b, True), z3.BVAddNoUnderflow(a, b)))
        if op == 'sub': return z3.Not(z3.And(z3.BVSubNoOverflow(a, b), z3.BVSubNoUnderflow(a, b, True)))
        return z3.Not(z3.And(z3.BVMulNoOverflow(a, b, True), z3.BVMulNoUnderflow(a, b)))
    quo, rem = QUO, REM
    store = staticmethod(z3.Store)
    load = staticmethod(z3.Select)

    @staticmethod
    def byte(S, a): return z3.LShR(z3.Select(S, a & ~7), (a & 7) << 3) & 255

    @staticmethod
    def put_byte(S, a, v): n = (a & 7) << 3; return z3.Store(S, a & ~7, z3.Select(S, a & ~7) & ~(z3.BitVecVal(255, 64) << n) | (v & 255) << n)


# A state: a, c, sp, bp, memory, the two words last compared, whether the last sum overflowed, where control went, divisions done,
# highest sp, and every address that was used: (address, whole word, sp at that time or None for the frame and the stack).
A, C, SP, BP, S, F, O, CTL, LOG, TOP, USED = range(11)
AT = {'a': A, 'c': C, 's': SP}


def test(D, cc, s):
    if cc == 'o': return s[O]
    if s[F] is None: return None
    a, b = s[F]
    if cc == 'e': return D.eq(a, b)
    if cc == 'ne': return D.no(D.eq(a, b))
    if cc == 'l': return D.lt(a, b)
    if cc == 'ge': return D.no(D.lt(a, b))
    if cc == 'g': return D.lt(b, a)
    if cc == 'le': return D.no(D.lt(b, a))
    if cc == 'b': return D.low(a, b)
    if cc == 'ae': return D.no(D.low(a, b))
    if cc == 'a': return D.low(b, a)
    return D.no(D.low(b, a))


def step(D, s, i, vals):
    """The state after one instruction, or None when the model does not cover it."""
    s = s[:]
    v = None
    if i.slot >= 0:
        v = vals[i.slot]
        if i.tail == ONE: v = D.sext(v, 8)
        elif i.tail == FOUR: v = D.sext(v, 32)
    op = i.op
    if i.mem == 'frame': addr = D.wrap(s[BP] + v)
    elif i.mem == 'reg': addr = D.wrap(FILE + v * 8)
    elif i.mem == 'abs': addr = v
    elif i.mem == 'ind': addr = s[AT[i.base]]
    elif i.mem == 'sib': addr = D.wrap(s[A] + s[C])
    elif i.mem == 'sib8': addr = D.wrap(s[C] + D.wrap(s[A] * 8))
    elif i.mem == 'disp': addr = D.wrap(s[AT[i.base]] + v)
    if op == 'lea': s[AT[i.dst]] = addr; return s
    if i.mem and i.mem != 'reg': s[USED] = s[USED] + ((addr, op not in ('loadb', 'storeb'), None if i.mem == 'frame' else s[SP]),)
    if op == 'store': s[S] = D.store(s[S], addr, s[AT[i.src]]); return s
    if op == 'storeb': s[S] = D.put_byte(s[S], addr, s[AT[i.src]]); return s
    if op == 'loadb': s[AT[i.dst]] = D.byte(s[S], addr); return s
    if op == 'popm':
        x = D.load(s[S], s[SP]); s[SP] = D.wrap(s[SP] + 8); s[TOP] += 8; s[S] = D.store(s[S], addr, x); return s
    if i.src == 'mem': x = D.load(s[S], addr)
    elif i.src == 'imm': x = v
    elif i.src: x = s[AT[i.src]]
    if op == 'mov': s[AT[i.dst]] = D.zext(x, 32) if i.src == 'imm' and i.tail != EIGHT else x
    elif op == 'zero': s[AT[i.dst]] = D.wrap(s[A] - s[A]); s[F] = s[O] = None
    elif op == 'push': s[SP] = D.wrap(s[SP] - 8); s[S] = D.store(s[S], s[SP], x)
    elif op == 'pop': s[AT[i.dst]] = D.load(s[S], s[SP]); s[SP] = D.wrap(s[SP] + 8); s[TOP] += 8
    elif op == 'drop': s[SP] = D.wrap(s[SP] + v); s[F] = s[O] = None
    elif op == 'reserve': s[SP] = D.wrap(s[SP] - v); s[F] = s[O] = None
    elif op == 'test': s[F] = (x, D.wrap(x - x)); s[O] = None
    elif op == 'set':
        if s[F] is None: return None
        s[A] = D.bit(test(D, i.cc, s))
    elif op == 'j':
        when = test(D, i.cc, s)
        if when is None: return None
        s[CTL] = (when, i.slot)
    elif op == 'jmp': s[CTL] = (True, i.slot)
    elif op == 'ret': s[CTL] = ('ret', -1)
    elif op in ('quo', 'rem'):
        s[LOG] = s[LOG] + ((s[A], s[C]),)
        s[A] = getattr(D, op)(s[A], s[C]); s[F] = s[O] = None
    elif op == 'neg':
        y = s[AT[i.dst]]; s[AT[i.dst]] = D.wrap(-y); s[F] = None; s[O] = D.overflow('sub', y - y, y)
    elif op == 'not': s[AT[i.dst]] = D.wrap(~s[AT[i.dst]])
    elif op == 'shl': s[AT[i.dst]] = D.shl(s[AT[i.dst]], x); s[F] = s[O] = None
    elif op == 'shr': s[AT[i.dst]] = D.shr(s[AT[i.dst]], x); s[F] = s[O] = None
    else:
        y = s[AT[i.dst]]
        if op == 'cmp': s[F] = (y, x); s[O] = D.overflow('sub', y, x); return s
        if op == 'imul': r, f, o = D.wrap(y * x), None, D.overflow('imul', y, x)
        elif op == 'add': r, f, o = D.wrap(y + x), None, D.overflow('add', y, x)
        elif op == 'sub': r, f, o = D.wrap(y - x), (y, x), D.overflow('sub', y, x)
        elif op in ('and', 'or', 'xor'):
            r = {'and': y & x, 'or': y | x, 'xor': y ^ x}[op]; f, o = (r, D.wrap(r - r)), None
        else: raise ValueError(op)
        s[AT[i.dst]] = r; s[F] = f; s[O] = o
    return s


def ins(op, code, text, **k):
    """Fill in what the instruction reads, writes and how often it touches memory."""
    dst, src, base, mem = k.get('dst', ''), k.get('src', ''), k.get('base', ''), k.get('mem', '')
    reads = {r for r in (src, base) if r in AT}
    if mem in ('sib', 'sib8'): reads |= {'a', 'c'}
    if dst and op not in ('mov', 'zero', 'pop', 'loadb', 'set', 'lea'): reads.add(dst)
    if op in ('set', 'j'): reads.add('f')
    if op in ('quo', 'rem'): reads |= {'a', 'c'}
    if op == 'ret': reads.add('a')
    if 's' in (src, base): reads.discard('s')
    writes = set() if op == 'cmp' or not dst else {dst}
    if op in ('quo', 'rem'): writes.add('a')
    if op in ('cmp', 'test', 'zero', 'drop', 'reserve', 'quo', 'rem', 'neg', 'shl', 'shr', 'imul', *ALU): writes.add('f')
    touch = (1 if mem and mem != 'reg' and op != 'lea' else 0) + (1 if op in ('push', 'pop', 'popm') else 0)
    return Ins(op, code, text, reads=frozenset(reads), writes=frozenset(writes), touch=touch, **k)


def modrm(reg, mem, base, tail):
    r = reg << 3
    if mem == 'frame': return bytes([(0x45 if tail == ONE else 0x85) | r])
    if mem == 'abs': return bytes([4 | r, 0x25])
    if mem == 'ind': return bytes([REG[base] | r])
    if mem == 'sib': return bytes([4 | r, 8])
    if mem == 'sib8': return bytes([4 | r, 0xC1])
    return bytes([(0x40 if tail == ONE else 0x80) | REG[base] | r])


def shown(mem, base):
    return {'frame': '[rbp+v]', 'abs': '[v]', 'ind': f'[r{base}x]', 'sib': '[rax+rcx]', 'sib8': '[rcx+rax*8]', 'disp': f'[r{base}x+v]'}[mem]


def touching(mem, base='', tail=NOTHING, slot=-1):
    """Every instruction with this memory operand."""
    k = dict(mem=mem, base=base, tail=tail, slot=slot); at = shown(mem, base); m = lambda r: modrm(r, mem, base, tail)
    for r, n in REG.items():
        yield ins('mov', b'\x48\x8B' + m(n), f'mov r{r}x, {at}', dst=r, src='mem', **k)
        yield ins('store', b'\x48\x89' + m(n), f'mov {at}, r{r}x', src=r, **k)
        yield ins('imul', b'\x48\x0F\xAF' + m(n), f'imul r{r}x, {at}', dst=r, src='mem', **k)
        for op, x in ALU.items():
            yield ins(op, bytes([0x48, x * 8 + 3]) + m(n), f'{op} r{r}x, {at}', dst=r, src='mem', **k)
        if mem != 'frame':
            yield ins('loadb', b'\x0F\xB6' + m(n), f'movzx e{r}x, byte {at}', dst=r, **k)
            yield ins('storeb', b'\x88' + m(n), f'mov byte {at}, {r}l', src=r, **k)
        if mem not in ('ind', 'abs'): yield ins('lea', b'\x48\x8D' + m(n), f'lea r{r}x, {at}', dst=r, **k)
    yield ins('push', b'\xFF' + m(6), f'push {at}', src='mem', **k)
    yield ins('popm', b'\x8F' + m(0), f'pop {at}', **k)


def lasting(slot):
    """Every instruction with a register that lasts over calls."""
    k = dict(mem='reg', slot=slot)
    for r, n in REG.items():
        m = bytes([0xC0 | n << 3])
        yield ins('mov', b'\x48\x8B' + m, f'mov r{r}x, R', dst=r, src='mem', tail=THIRD, **k)
        yield ins('store', b'\x48\x89' + m, f'mov R, r{r}x', src=r, tail=THIRD, **k)
        yield ins('imul', b'\x48\x0F\xAF' + m, f'imul r{r}x, R', dst=r, src='mem', tail=FOURTH, **k)
        for op, x in ALU.items(): yield ins(op, bytes([0x48, x * 8 + 3]) + m, f'{op} r{r}x, R', dst=r, src='mem', tail=THIRD, **k)
    yield ins('push', b'\x40\x50', 'push R', src='mem', tail=SECOND, **k)
    yield ins('popm', b'\x40\x58', 'pop R', tail=SECOND, **k)


def plain():
    """Every instruction without a value."""
    for r, n in REG.items():
        o = 'c' if r == 'a' else 'a'
        yield ins('mov', bytes([0x48, 0x89, 0xC0 | REG[o] << 3 | n]), f'mov r{r}x, r{o}x', dst=r, src=o)
        yield ins('zero', bytes([0x31, 0xC0 | n * 9]), f'xor e{r}x, e{r}x', dst=r)
        yield ins('push', bytes([0x50 | n]), f'push r{r}x', src=r)
        yield ins('pop', bytes([0x58 | n]), f'pop r{r}x', dst=r)
        yield ins('test', bytes([0x48, 0x85, 0xC0 | n * 9]), f'test r{r}x, r{r}x', src=r)
        yield ins('not', bytes([0x48, 0xF7, 0xD0 | n]), f'not r{r}x', dst=r)
        yield ins('mov', bytes([0x48, 0x89, 0xE0 | n]), f'mov r{r}x, rsp', dst=r, src='s')
        yield ins('neg', bytes([0x48, 0xF7, 0xD8 | n]), f'neg r{r}x', dst=r)
        yield ins('imul', bytes([0x48, 0x0F, 0xAF, 0xC0 | n << 3 | REG[o]]), f'imul r{r}x, r{o}x', dst=r, src=o)
        for op, x in ALU.items():
            yield ins(op, bytes([0x48, x * 8 + 1, 0xC0 | REG[o] << 3 | n]), f'{op} r{r}x, r{o}x', dst=r, src=o)
        yield from touching('ind', r)
    yield from touching('sib')
    yield from touching('sib8')
    yield ins('shl', b'\x48\xD3\xE0', 'shl rax, cl', dst='a', src='c')
    yield ins('shr', b'\x48\xD3\xE8', 'shr rax, cl', dst='a', src='c')
    yield ins('quo', b'\x48\x99\x48\xF7\xF9', 'cqo; idiv rcx', count=2)
    yield ins('rem', b'\x48\x99\x48\xF7\xF9\x48\x89\xD0', 'cqo; idiv rcx; mov rax, rdx', count=3)
    yield ins('ret', b'\xC9\xC3', 'leave; ret', count=2)
    for cc, x in CC.items():
        yield ins('set', bytes([0x0F, 0x90 | x, 0xC0, 0x0F, 0xB6, 0xC0]), f'set{cc} al; movzx eax, al', dst='a', cc=cc, count=2)


def valued(kind, slot, short):
    """Every instruction that ends in a value of this kind."""
    tail = ONE if short else FOUR
    if kind == 'jump':
        yield ins('jmp', b'\xE9', 'jmp v', tail=JUMP, slot=slot)
        for cc, x in JUMPS.items(): yield ins('j', bytes([0x0F, 0x80 | x]), f'j{cc} v', cc=cc, tail=JUMP, slot=slot)
    elif kind == 'reg': yield from lasting(slot)
    elif kind == 'frame': yield from touching('frame', '', tail, slot)
    elif kind == 'abs': yield from touching('abs', '', FOUR, slot)
    elif kind == 'drop': yield ins('drop', b'\x48\x83\xC4' if short else b'\x48\x81\xC4', 'add rsp, v', tail=tail, slot=slot)
    elif kind == 'reserve': yield ins('reserve', b'\x48\x83\xEC' if short else b'\x48\x81\xEC', 'sub rsp, v', tail=tail, slot=slot)
    elif kind == 'wide': yield ins('mov', b'\x48\xB8', 'movabs rax, v', dst='a', src='imm', tail=EIGHT, slot=slot)
    elif kind in ('imm', 'off'):
        if kind == 'imm': yield from touching('abs', '', FOUR, slot)
        yield ins('push', b'\x6A' if short else b'\x68', 'push v', src='imm', tail=tail, slot=slot)
        for r, n in REG.items():
            yield from touching('disp', r, tail, slot)
            yield ins('mov', bytes([0xB8 | n]), f'mov e{r}x, v', dst=r, src='imm', tail=FOUR, slot=slot)
            yield ins('imul', bytes([0x48, 0x6B if short else 0x69, 0xC0 | n * 9]), f'imul r{r}x, r{r}x, v', dst=r, src='imm', tail=tail, slot=slot)
            yield ins('shl', bytes([0x48, 0xC1, 0xE0 | n]), f'shl r{r}x, v', dst=r, src='imm', tail=ONE, slot=slot)
            yield ins('shr', bytes([0x48, 0xC1, 0xE8 | n]), f'shr r{r}x, v', dst=r, src='imm', tail=ONE, slot=slot)
            for op, x in ALU.items():
                code = (bytes([0x48, 0x83, 0xC0 | x << 3 | n]) if short else
                        bytes([0x48, x * 8 + 5]) if r == 'a' else bytes([0x48, 0x81, 0xC1 | x << 3]))
                yield ins(op, code, f'{op} r{r}x, v', dst=r, src='imm', tail=tail, slot=slot)
