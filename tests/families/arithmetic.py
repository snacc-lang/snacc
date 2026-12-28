"""Operators on edge values, random sums, and which operator takes hold first."""
import itertools, random
from suite import Case
from .asks import HIGH, LOW, SOME, ask, batches, whole


def arithmetic():
    # Through a function, so the values are not known where the operator stands.
    fns = ''.join(f'{n} := (a: int, b: int) -> int {{ a {o} b }}\n{n}_byte := (a: u8, b: u8) -> u8 {{ a {o} b }}\n' for n, o in zip(('add', 'sub', 'mul', 'div', 'rem'), '+-*/%'))
    asks = [ask(f'{n}({a}, {b})', whole(o, a, b)) for n, o in zip(('add', 'sub', 'mul', 'div', 'rem'), '+-*/%') for a in SOME for b in SOME]
    small = [0, 1, 2, 3, 15, 16, 17, 127, 128, 254, 255]
    asks += [ask(f'{n}_byte({a}, {b})', whole(o, a, b), 0, 255) for n, o in zip(('add', 'sub', 'mul', 'div', 'rem'), '+-*/%') for a in small for b in small]
    yield from batches('arithmetic', 'every operator on edge values', asks, fns)
    tests = {'==': lambda a, b: a == b, '!=': lambda a, b: a != b, '<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b}
    yield from batches('arithmetic', 'every comparison on edge values', [(f'{a} {o} {b}', '=', str(f(a, b))) for o, f in tests.items() for a in SOME[::2] for b in SOME[::2]])
    u = lambda n: n & (1 << 64) - 1; s = lambda n: u(n) - (1 << 64) if u(n) >> 63 else u(n)
    bits = {'both': lambda a, b: s(u(a) & u(b)), 'either': lambda a, b: s(u(a) | u(b)), 'differ': lambda a, b: s(u(a) ^ u(b)), 'add': lambda a, b: s(a + b), 'subtract': lambda a, b: s(a - b), 'multiply': lambda a, b: s(a * b)}
    asks = [(f'bits.{n}({a}, {b})', '=', str(f(a, b))) for n, f in bits.items() for a in SOME[::2] for b in SOME[::2]]
    asks += [(f'bits.{n}({a}, {b})', '=', str(s(u(a) << b if n == 'shift_left' else u(a) >> b))) for n in ('shift_left', 'shift_right') for a in SOME for b in (0, 1, 31, 32, 63)]
    asks += [(f'bits.{n}(1, {b})', 'panics', 'number.shift') for n in ('shift_left', 'shift_right') for b in (-1, 64, 65, HIGH, LOW)] + [(f'bits.flip({a})', '=', str(-a - 1)) for a in SOME]
    yield from batches('arithmetic', 'bits', asks)


def expressions():
    """Random sums with random parentheses. The answer comes from the tree, the text from its shape."""
    r = random.Random(1); rank = {'*': 2, '/': 2, '%': 2, '+': 1, '-': 1}
    def tree(d):
        if d == 0 or r.random() < .15: return r.choice([0, 1, 2, 3, 5, 7, 10, 100, 1 << 31, HIGH, r.randint(0, 999)])
        return r.choice('+-*/%+-*'), tree(d - 1), tree(d - 1)
    def value(t):
        if isinstance(t, int): return t
        a = value(t[1])
        if isinstance(a, str): return a
        b = value(t[2])
        if isinstance(b, str): return b
        v = whole(t[0], a, b); return v if isinstance(v, str) or LOW <= v <= HIGH else 'number.overflow'
    def text(t, side=''):
        if isinstance(t, int): return str(t)
        op, a, b = t
        def part(x, right):
            s = text(x)
            if isinstance(x, int): return s
            need = rank[x[0]] < rank[op] + right or rank[x[0]] == rank[op] == 2 and '%' in (op, x[0])
            return f'({s})' if need or r.random() < .1 else s
        return f'{part(a, 0)} {op} {part(b, 1)}'
    trees = [tree(4) for _ in range(3000)]
    yield from batches('expressions', 'random arithmetic', [ask(text(t), value(t)) for t in trees], size=100)


def precedence():
    """Two operators in a row: refused, or the same as with the parentheses the table in syntax.md gives."""
    level = {**dict.fromkeys('*/%', 1), '+': 2, '-': 2, **dict.fromkeys(('==', '!=', '<', '<=', '>', '>='), 3), 'and': 4, 'or': 4}
    for a, b in itertools.product(level, level):
        name = f'{a} then {b}'; la, lb = level[a], level[b]; bad = ''
        if la == lb == 4 and a != b: bad = 'operator.and_or'
        elif la == lb == 3: bad = 'operator.chain'
        elif la == lb == 1 and '%' in (a, b): bad = 'operator.remainder'
        kinds = lambda op: 'bool' if op in ('and', 'or') else 'int'
        if bad: yield Case(name, {'main': f'f := (x: {kinds(a)}, y: int, z: {kinds(b)}) -> int {{\n_ = x {a} y {b} z // here\n0 }}'}, refused=bad, line=2, where='precedence'); continue
        left = la <= lb; whole_ = f'(x {a} y) {b} z' if left else f'x {a} (y {b} z)'
        # Types that make the right grouping work.
        first = lambda op: 'bool' if op in ('and', 'or') else 'int'; gives = lambda op: 'int' if level[op] < 3 else 'bool'
        tx, ty, tz = first(a), first(a) if left else first(b), first(b)
        if (left and gives(a) != first(b)) or (not left and gives(b) != first(a)): yield Case(name, {'main': f'f := (x: {tx}, y: {ty}, z: {tz}) {{\n_ = x {a} y {b} z // here\n}}'}, refused='type.mismatch', line=2, where='precedence'); continue
        out = gives(b) if left else gives(a); vals = {'int': ('7', '2', '3'), 'bool': ('True', 'False')}
        calls = [f'({x}, {y}, {z})' for x in vals[tx][:2] for y in vals[ty][-2:] for z in vals[tz][:2]]
        yield Case(name, {'main': f'f := (x: {tx}, y: {ty}, z: {tz}) -> {out} {{ x {a} y {b} z }}\ng := (x: {tx}, y: {ty}, z: {tz}) -> {out} {{ {whole_} }}'}, [(f'f{c}', '=', f'g{c}') for c in calls], where='precedence')
