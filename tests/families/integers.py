"""Every kind of integer: operators, wrapping, conversions, mixing, bits, and how they stand in memory. The answers are worked out here."""
import itertools
from .asks import batches

KINDS = {'i8': (8, True), 'i16': (16, True), 'i32': (32, True), 'int': (64, True), 'u8': (8, False), 'u16': (16, False), 'u32': (32, False), 'u64': (64, False)}


def reach(kind):
    bits, signed = KINDS[kind]
    return (-(1 << bits - 1), (1 << bits - 1) - 1) if signed else (0, (1 << bits) - 1)


def cut(n, kind):
    bits, signed = KINDS[kind]
    n &= (1 << bits) - 1
    return n - (1 << bits) if signed and n >> bits - 1 else n


def fits(n, kind):
    low, high = reach(kind)
    return low <= n <= high


def edges(kind):
    low, high = reach(kind)
    return sorted({low, low + 1, high // 2 + 1, high - 1, high, 0, 1, 2, 7} | ({-1, -2} if low else set()))


def quotient(a, b): return abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)


def exact(op, a, b):
    if op in '/%' and b == 0: return 'number.zero'
    return {'+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: quotient(a, b), '%': lambda: a - b * quotient(a, b)}[op]()


def told(expression, value, kind, code='number.overflow'):
    if isinstance(value, str): return expression, 'panics', value
    return (expression, '=', str(value)) if fits(value, kind) else (expression, 'panics', code)


def holds(small, large):
    (a, b), (c, d) = reach(small), reach(large)
    return c <= a and b <= d


OPS = dict(zip(('add', 'sub', 'mul', 'div', 'rem'), '+-*/%'))
WRAPS = {'add': '+%', 'sub': '-%', 'mul': '*%'}


def operators():
    for kind in KINDS:
        some = edges(kind)
        fns = ''.join(f'{n} := (a: {kind}, b: {kind}) -> {kind} {{ a {op} b }}\n' for n, op in OPS.items())
        fns += ''.join(f'{n}_wraps := (a: {kind}, b: {kind}) -> {kind} {{ a {op} b }}\n' for n, op in WRAPS.items())
        yield from batches('integers', f'{kind}: exact or a panic', [told(f'{n}({a}, {b})', exact(op, a, b), kind) for n, op in OPS.items() for a in some for b in some], fns)
        yield from batches('integers', f'{kind}: wrapping', [(f'{n}_wraps({a}, {b})', '=', str(cut(exact(OPS[n], a, b), kind))) for n in WRAPS for a in some for b in some], fns)
        # A number that stands in the program is worked with in other ways than one that comes from elsewhere.
        known = [(op, b) for op in '+-*/%' for b in some if b and b != -1]
        fns = ''.join(f'known_{i} := (a: {kind}) -> {kind} {{ a {op} {b if b >= 0 else f"({b})"} }}\n' for i, (op, b) in enumerate(known))
        yield from batches('integers', f'{kind}: with a number that is known', [told(f'known_{i}({a})', exact(op, a, b), kind) for i, (op, b) in enumerate(known) for a in some], fns)
        tests = {'==': lambda a, b: a == b, '!=': lambda a, b: a != b, '<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b}
        fns = ''.join(f'is_{i} := (a: {kind}, b: {kind}) -> bool {{ a {op} b }}\npicks_{i} := (a: {kind}, b: {kind}) -> int {{ if a {op} b {{ return 1 }}, 0 }}\n' for i, op in enumerate(tests))
        yield from batches('integers', f'{kind}: compared', [ask for i, f in enumerate(tests.values()) for a in some for b in some for ask in ((f'is_{i}({a}, {b})', '=', str(f(a, b))), (f'picks_{i}({a}, {b})', '=', str(int(f(a, b)))))], fns)
        if KINDS[kind][1]: yield from batches('integers', f'{kind}: below 0', [told(f'less({a})', -a, kind) for a in some], f'less := (a: {kind}) -> {kind} {{ -a }}\n')
        yield from batches('integers', f'{kind}: as a string', [(f'"{{same({a})}}"', '=', f'"{a}"') for a in some] + [(f'{kind}.least()', '=', str(reach(kind)[0])), (f'{kind}.most()', '=', str(reach(kind)[1]))], f'same := (a: {kind}) -> {kind} {{ a }}\n')


def conversions():
    for one, other in itertools.product(KINDS, KINDS):
        fns = f'as_it_is := (n: {one}) -> {other} {{ {other}(n) }}\nmaybe := (n: {one}) -> Option({other}) {{ {other}.from(n) }}\nlow := (n: {one}) -> {other} {{ {other}.truncate(n) }}\n'
        asks = []
        for n in edges(one):
            asks += [told(f'as_it_is({n})', n, other, 'number.range'), (f'maybe({n})', '=', f'Some({n})' if fits(n, other) else 'None'), (f'low({n})', '=', str(cut(n, other)))]
        yield from batches('integers', f'{one} to {other}', asks, fns)


def mixing():
    """Two kinds side by side, alone and where a wider one is wanted."""
    for one, other in itertools.product(KINDS, KINDS):
        if one == other or not (holds(one, other) or holds(other, one)): continue
        wide = other if holds(one, other) else one
        fns = ''.join(f'{n} := (a: {one}, b: {other}) -> {wide} {{ a {op} b }}\n' for n, op in OPS.items()) + f'before := (a: {one}, b: {other}) -> bool {{ a < b }}\nsame := (a: {one}, b: {other}) -> bool {{ a == b }}\n'
        pairs = [(a, b) for a in edges(one)[::2] + [reach(one)[1]] for b in edges(other)[::2] + [reach(other)[1]]]
        asks = [told(f'{n}({a}, {b})', exact(op, a, b), wide) for n, op in OPS.items() for a, b in pairs]
        asks += [ask for a, b in pairs for ask in ((f'before({a}, {b})', '=', str(a < b)), (f'same({a}, {b})', '=', str(a == b)))]
        yield from batches('integers', f'{one} with {other}', asks, fns)
    for one, wide in itertools.product(KINDS, KINDS):
        if one == wide or not holds(one, wide): continue
        fns = f'''product := (a: {one}, b: {one}) -> {wide} {{ a * b }}
both := (a: {one}, b: {one}, c: {wide}) -> {wide} {{ a * b + c }}
turned := (a: {one}, b: {one}, c: {wide}) -> {wide} {{ c + a * b }}
above := (a: {one}, b: {one}, c: {wide}) -> bool {{ a * b > c }}
named := (a: {one}, b: {one}) -> {wide} {{ out: {wide} = a - b, out }}
'''
        asks = []
        for a, b in itertools.product(edges(one)[::2] + [reach(one)[1]], repeat=2):
            asks += [told(f'product({a}, {b})', a * b, wide), told(f'named({a}, {b})', a - b, wide)]
            for c in (1, reach(wide)[1]):
                whole = a * b if not fits(a * b, wide) else a * b + c
                asks += [told(f'{n}({a}, {b}, {c})', whole, wide) for n in ('both', 'turned')]
                asks.append((f'above({a}, {b}, {c})', '=', str(a * b > c)) if fits(a * b, wide) else (f'above({a}, {b}, {c})', 'panics', 'number.overflow'))
        yield from batches('integers', f'{one} worked out as {wide}', asks, fns)


def bitwise():
    for kind, (bits, signed) in KINDS.items():
        some = edges(kind); mask = (1 << bits) - 1
        fns = ''.join(f'{n} := (a: {kind}, b: {kind}) -> {kind} {{ bits.{n}(a, b) }}\n' for n in ('both', 'either', 'differ')) + f'flip := (a: {kind}) -> {kind} {{ bits.flip(a) }}\n'
        fns += ''.join(f'{n} := (a: {kind}, by: int) -> {kind} {{ bits.shift_{n}(a, by) }}\n' for n in ('left', 'right'))
        work = {'both': lambda a, b: a & b, 'either': lambda a, b: a | b, 'differ': lambda a, b: a ^ b}
        asks = [(f'{n}({a}, {b})', '=', str(cut(f(a, b), kind))) for n, f in work.items() for a in some for b in some] + [(f'flip({a})', '=', str(cut(~a, kind))) for a in some]
        for a, by in itertools.product(some, (0, 1, bits // 2, bits - 1)): asks += [(f'left({a}, {by})', '=', str(cut(a << by, kind))), (f'right({a}, {by})', '=', str(cut((a & mask) >> by, kind)))]
        asks += [(f'{n}(1, {by})', 'panics', 'number.shift') for n in ('left', 'right') for by in (-1, bits, bits + 1, 1 << 40)]
        yield from batches('integers', f'{kind}: bits', asks, fns)


def memory():
    """In lists, records, variants and behind references, with something else right beside it that has to stay as it is."""
    for kind in KINDS:
        low, high = reach(kind); some = edges(kind); one, other = some[0], some[-1]
        fns = f'''Beside := (before: {kind}, it: {kind}, after: {kind})
Maybe := Nope | Here({kind}) | Both({kind}, str, {kind})
write := (to: &var {kind}, n: {kind}) {{ to = n }}
through := (first: {kind}, n: {kind}) -> {kind} {{ var it := first, write(&var it, n), it }}
field := (first: {kind}, n: {kind}) -> Beside {{ var it := Beside(first, first, first), write(&var it.it, n), it }}
item := (first: {kind}, n: {kind}) -> List({kind}) {{ var all := [first, first, first, first, first], write(&var all[1], n), all[3] = n, all }}
grown := (n: {kind}) -> List({kind}) {{ var all: List({kind}) = [], for _ in 0..20 {{ all.push!(n) }}, all }}
total := (all: &List({kind})) -> int {{ var out := 0, for one in all {{ if one == {other} {{ out = out + 1 }} }}, out }}
inside := (n: {kind}) -> {kind} {{ Both(n, "x", n) is Both(a, _, b) and a == b => b, 1 }}
after := (first: {kind}, n: {kind}) -> bool {{ var it := first, write(&var it, n), it < {other} }}
kept := (n: {kind}) -> {kind} {{ it := Rc(n), one := it.value(), one }}
counted := (n: {kind}) -> {kind} {{ var it: {kind} = 0, step := () -> {kind} {{ n }}, it = step(), it }}
table := [{', '.join(map(str, some))}, {other}]
short: List({kind}) = [{', '.join(map(str, some))}]
Port := {kind}
'''
        asks = []
        for a, b in itertools.product(some, some):
            asks += [(f'through({a}, {b})', '=', str(b)), (f'field({a}, {b})', '=', f'Beside({a}, {b}, {a})'), (f'item({a}, {b})', '=', f'[{a}, {b}, {a}, {b}, {a}]'), (f'after({a}, {b})', '=', str(b < other))]
        for i, n in enumerate(some):
            asks += [(f'total(&grown({n}))', '=', str(20 * (n == other))), (f'inside({n})', '=', str(n)), (f'kept({n})', '=', str(n)), (f'counted({n})', '=', str(n)), (f'short[{i}]', '=', str(n)), (f'Port({n})', '=', str(n)),
                     (f'grown({n}).copy() == grown({n})', '=', 'True'), (f'bits.hash(&through(1, {n})) == bits.hash(&through(0, {n}))', '=', 'True')]
        if kind != 'u64': asks += [(f'table[{i}]', '=', str(n)) for i, n in enumerate(some)]
        else: fns = fns.replace('table := ', 'table: List(u64) = ')
        yield from batches('integers', f'{kind}: in memory', asks, fns)

