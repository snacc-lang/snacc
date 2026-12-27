"""Families of cases that are too many to write. Each works out its answers here, without looking at reference/."""
import itertools, random
from suite import Case

LOW, HIGH = -(1 << 63), (1 << 63) - 1
SOME = [LOW, LOW + 1, -(1 << 32), -256, -7, -2, -1, 0, 1, 2, 3, 10, 255, 1 << 31, (1 << 62), HIGH - 1, HIGH]


def whole(op, a, b):
    """School arithmetic with the fraction dropped, or the code it stops with."""
    if op in '/%' and b == 0: return 'number.zero'
    if op in '/%':
        q = 0; x, y = abs(a), abs(b); q = x // y; r = x - q * y
        return (q if (a >= 0) == (b > 0) else -q) if op == '/' else (r if a >= 0 else -r)
    return {'+': a + b, '-': a - b, '*': a * b}[op]
def ask(e, v, low=LOW, high=HIGH):
    if isinstance(v, str): return e, 'stops', v
    return (e, '=', str(v)) if low <= v <= high else (e, 'stops', 'number.overflow')
def batches(where, name, asks, files='', size=60):
    for i in range(0, len(asks), size): yield Case(f'{name} {i // size}', {'main': files}, asks[i:i + size], where=where)


def arithmetic():
    # Through a function, so the values are not known where the operator stands.
    fns = ''.join(f'{n} = (a: Int, b: Int) -> Int {{ a {o} b }}\n{n}_byte = (a: Byte, b: Byte) -> Byte {{ a {o} b }}\n' for n, o in zip(('add', 'sub', 'mul', 'div', 'rem'), '+-*/%'))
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
    asks += [(f'bits.{n}(1, {b})', 'stops', 'number.shift') for n in ('shift_left', 'shift_right') for b in (-1, 64, 65, HIGH, LOW)] + [(f'bits.flip({a})', '=', str(-a - 1)) for a in SOME]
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
    """Two operators in a row: refused, or the same as with the parentheses the table in text.md gives."""
    level = {**dict.fromkeys('*/%', 1), '+': 2, '-': 2, **dict.fromkeys(('==', '!=', '<', '<=', '>', '>='), 3), 'and': 4, 'or': 4}
    for a, b in itertools.product(level, level):
        name = f'{a} then {b}'; la, lb = level[a], level[b]; bad = ''
        if la == lb == 4 and a != b: bad = 'operator.and_or'
        elif la == lb == 3: bad = 'operator.chain'
        elif la == lb == 1 and '%' in (a, b): bad = 'operator.remainder'
        kinds = lambda op: 'Bool' if op in ('and', 'or') else 'Int'
        if bad: yield Case(name, {'main': f'f = (x: {kinds(a)}, y: Int, z: {kinds(b)}) -> Int {{\n_ = x {a} y {b} z // here\n0 }}'}, refused=bad, line=2, where='precedence'); continue
        left = la <= lb; whole_ = f'(x {a} y) {b} z' if left else f'x {a} (y {b} z)'
        # Types that make the right grouping work.
        first = lambda op: 'Bool' if op in ('and', 'or') else 'Int'; gives = lambda op: 'Int' if level[op] < 3 else 'Bool'
        tx, ty, tz = first(a), first(a) if left else first(b), first(b)
        if (left and gives(a) != first(b)) or (not left and gives(b) != first(a)): yield Case(name, {'main': f'f = (x: {tx}, y: {ty}, z: {tz}) {{\n_ = x {a} y {b} z // here\n}}'}, refused='type.mismatch', line=2, where='precedence'); continue
        out = gives(b) if left else gives(a); vals = {'Int': ('7', '2', '3'), 'Bool': ('True', 'False')}
        calls = [f'({x}, {y}, {z})' for x in vals[tx][:2] for y in vals[ty][-2:] for z in vals[tz][:2]]
        yield Case(name, {'main': f'f = (x: {tx}, y: {ty}, z: {tz}) -> {out} {{ x {a} y {b} z }}\ng = (x: {tx}, y: {ty}, z: {tz}) -> {out} {{ {whole_} }}'}, [(f'f{c}', '=', f'g{c}') for c in calls], where='precedence')


def characters():
    good = {'n': 10, 't': 9, '"': 34, "'": 39, '\\': 92, '{': 123, '}': 125}
    for i in range(32, 127):
        c = chr(i)
        if c == 'x': continue
        if c in good: yield Case(f'escape {c}', {'main': ''}, [(f"'\\{c}'.int()", '=', str(good[c])), (f'"\\{c}"[0].int()', '=', str(good[c])), (f'"\\{c}".size()', '=', '1')], where='characters')
        else: yield Case(f'escape {c}', {'main': f'a = 1\nb = "\\{c}" // here'}, refused='text.escape', line=2, where='characters')
    yield from batches('characters', 'every byte', [(f"'\\x{i:02{k}}'.int()", '=', str(i)) for i in range(256) for k in 'xX'])
    plain = [i for i in range(32, 127) if chr(i) not in '\'\\']; yield from batches('characters', 'plain characters', [(f"'{chr(i)}'.int()", '=', str(i)) for i in plain])
    known = set('=:|.?<>+-*/%&()[]{},"\'_') | set(map(chr, range(48, 58))) | set(map(chr, range(65, 91))) | set(map(chr, range(97, 123)))
    for i in range(33, 127):
        if chr(i) not in known: yield Case(f'symbol {chr(i)}', {'main': f'a = 1\nb = {chr(i)} // here'}, refused='text.symbol', line=2, where='characters')
    for t, v in {'0': 0, '007': 7, '1_000': 1000, '0xFF': 255, '0xff': 255, '0b101': 5, '0x7FFF_FFFF_FFFF_FFFF': HIGH, str(HIGH): HIGH, '-' + str(1 << 63): LOW}.items(): yield Case(f'number {t}', {'main': ''}, [(t, '=', str(v))], where='characters')
    for t in ('1_', '1__0', '0x', '0b2', '0xG', '12a', '0b', '1_a', '0x_1'): yield Case(f'number {t}', {'main': f'a = 1\nb = {t} // here'}, refused='text.number', line=2, where='characters')
    for t in (str(1 << 63), '0xFFFFFFFFFFFFFFFF', str(1 << 70), '-' + str((1 << 63) + 1)): yield Case(f'number {t}', {'main': f'a = 1\nb = {t} // here'}, refused='text.number_size', line=2, where='characters')


def choices():
    """Random choices over random types. Whether they are complete is decided by trying every value."""
    r = random.Random(3)
    def kinds(): return [(f'K{i}', [r.choice(['Bool', 'Side']) for _ in range(r.randint(0, 2))]) for i in range(r.randint(1, 3))]
    for n in range(1200):
        ks = kinds(); alts = {'Bool': [('True', []), ('False', [])], 'Side': [('Left', []), ('Right', ['Bool'])], 'T': ks}
        def every(t): return [(k, vs) for k, parts in alts[t] for vs in itertools.product(*map(every, parts))]
        def pattern(t, d=0):
            if r.random() < (.12 if d == 0 else .35): return None
            if r.random() < .15: return ('|', [pattern(t, 3) or None for _ in range(2)])
            k, parts = r.choice(alts[t]); return k, [pattern(p, d + 1) for p in parts]
        def fits(p, v):
            if p is None: return True
            if p[0] == '|': return any(fits(q, v) for q in p[1])
            return p[0] == v[0] and all(map(fits, p[1], v[1]))
        def write(p, top=True):
            if p is None: return '_'
            if p[0] == '|': return ' | '.join(write(q, False) for q in p[1])
            return p[0] + (f'({", ".join(map(write, p[1]))})' if p[1] else '')
        def literal(v): return v[0] + (f'({", ".join(map(literal, v[1]))})' if v[1] else '')
        ps = [pattern('T') for _ in range(r.randint(1, 5))]
        if r.random() < .5: ps.append(None)
        values, left, dead = every('T'), every('T'), None
        for i, p in enumerate(ps):
            if not any(fits(p, v) for v in left): dead = i; break
            left = [v for v in left if not fits(p, v)]
        types = 'Side = Left | Right(Bool)\nT = ' + ' | '.join(k + (f'({", ".join(ps_)})' if ps_ else '') for k, ps_ in ks) + (' | Spare' if len(ks) == 1 else '')
        if len(ks) == 1: 
            spare = ('Spare', ()); values = values + [spare]; ks.append(('Spare', [])); left = values; dead = None
            for i, p in enumerate(ps):
                if not any(fits(p, v) for v in left): dead = i; break
                left = [v for v in left if not fits(p, v)]
        body = 'f = (t: T) -> Int {\n    t is {\n' + ''.join(f'        {write(p)} => {i}\n' for i, p in enumerate(ps)) + '    }\n}'
        c = Case(f'random {n}', {'main': types + '\n' + body}, where='choices')
        if dead is not None: c.refused, c.line = 'choose.never', 5 + dead
        elif left: c.refused = 'choose.missing'
        else: c.asks = [(f'f({literal(v)})', '=', str(next(i for i, p in enumerate(ps) if fits(p, v)))) for v in values]
        yield c


def leaving():
    """Every way to leave, from every depth: what still runs is counted."""
    inner = {'arm return': 'x == {k} => return log + 1000', 'if return': 'if x == {k} {{ return log + 1000 }}', 'arm break': 'x == {k} => break', 'if break': 'if x == {k} {{ break }}',
             'arm continue': 'x == {k} => continue', 'if continue': 'if x == {k} {{ continue }}', 'choice break': 'x is {{ {k} => break, _ => () }}', 'choice continue': 'x is {{ {k} => continue, _ => () }}',
             'choice return': 'x is {{ {k} => return log + 1000, _ => () }}', 'else break': 'if x != {k} {{ }} else {{ break }}', 'block continue': '{{ x == {k} => continue }}', 'nothing': 'if x == {k} {{ }}'}
    heads = {'range': 'loop x in 0..5', 'list': 'loop x in [0, 1, 2, 3, 4]', 'condition': 'var i = -1\n    loop i < 4', 'forever': 'var i = -1\n    loop'}
    for (h, head), (n, line), k in itertools.product(heads.items(), inner.items(), range(-1, 6)):
        start = {'condition': 'i := i + 1\n        x = i', 'forever': 'i >= 4 => break\n        i := i + 1\n        x = i'}.get(h, '')
        log = 0; out = None
        for x in range(5):
            log += 1
            if x == k:
                if 'return' in n: out = log + 1000; break
                if 'break' in n: break
                if 'continue' in n: continue
            log += 10
        src = f'f = () -> Int {{\n    var log = 0\n    {head} {{\n        {start}\n        log := log + 1\n        {line.format(k=k)}\n        log := log + 10\n    }}\n    log\n}}'
        yield Case(f'{n} at {k} in a {h} loop', {'main': src}, [('f()', '=', str(out if out is not None else log))], where='leaving')


def lending():
    """Using a value while a reference to it, or to a part of it, is alive."""
    lent = {'x.a': ('a',), 'x.b': ('b',), 'x': ()}
    uses = {'reads': ('_ = {p} == {p}', 'read'), 'changes': ('{p} := {v}', 'change'), 'reads by reference': ('look{t}(&{p})', 'read'), 'changes by reference': ('touch{t}!(&var {p})', 'change')}
    types = 'P = (n: Int)\nX = (a: P, b: P)\nlook_p = (p: &P) { }\ntouch_p! = (p: &var P) { }\nlook_x = (x: &X) { }\ntouch_x! = (x: &var X) { }\n'
    for (what, path), var, (use, (line, how)), (other, opath), after in itertools.product(lent.items(), (False, True), uses.items(), lent.items(), (False, True)):
        whole_ = other == 'x'; value = 'X(P(1), P(2))' if whole_ else 'P(9)'
        meets = path[:len(opath)] == opath[:len(path)]; bad = meets and (var or how == 'change') and not after
        ref = f'r = {"&var " if var else "&"}{what}'; act = line.format(p=other, v=value, t='_x' if whole_ else '_p')
        # `after`: the reference is held by an inner block that has ended.
        body = f'{{ {ref}, () }}\n    {act} // here' if after else f'{ref}\n    {act} // here'
        c = Case(f'{use} {other} while {"&var " if var else "&"}{what} is {"gone" if after else "held"}', {'main': types + f'f = () -> Int {{\n    var x = X(P(1), P(2))\n    {body}\n    0\n}}'}, where='lending')
        if bad: c.refused, c.line = 'loan.busy', 10
        else: c.asks = [('f()', '=', '0')]
        yield c


def moving():
    """A list used after each way of giving it away or lending it."""
    take = {'a definition': 'b = {x}', 'a change': 'other := {x}', 'an argument': '_ = eat({x})', 'a list': 'b = [{x}]', 'a group': 'b = ({x}, 1)', 'a type': 'b = Box({x})', 'taking apart': '(p, q) = ({x}, 1)'}
    keep = {'copying': 'b = {x}.copy()', 'lending': '_ = size(&{x})', 'a call with a dot': '_ = {x}.size()', 'comparing': '_ = {x} == {x}', 'looping': 'loop i in {x} { _ = i }'}
    shapes = {'': '{0}', 'in an if': 'if yes {{ {0} }}', 'in both branches': 'if yes {{ {0} }} else {{ {0} }}', 'in a loop': 'loop i in 0..2 {{ _ = i, {0} }}', 'then leaving': 'if yes {{ {0}, return 5 }}', 'then a new value': '{0}\n    x := [4]'}
    pre = 'Box = (items: List(Int))\neat = (x: List(Int)) -> Int { x.size() }\nsize = (x: &List(Int)) -> Int { x.size() }\n'
    for (n, act), (s, shape) in itertools.product({**take, **keep}.items(), shapes.items()):
        gone = n in take; act = act.replace('{x}', 'x').replace('i in', 'j in').replace('_ = i', '_ = j') if n == 'looping' else act.replace('{x}', 'x')
        src = pre + f'f = (yes: Bool) -> Int {{\n    var x = [1, 2]\n    var other = [0]\n    other.push!(1)\n    {shape.format(act)}\n    x.size()\n}}'
        c = Case(f'{n} {s}'.strip(), {'main': src}, where='moving'); size = 1 if s == 'then a new value' else 2
        if gone and s not in ('then leaving', 'then a new value'): c.refused = 'move.used'
        else: c.asks = [('f(False)', '=', str(size)), ('f(True)', '=', '5' if s == 'then leaving' else str(size))]
        yield c


class Wild:
    """A random program and, next to it, what it does: worked out while it is written down."""
    OPS = {'+': 3, '-': 3, '*': 4, '<': 2, '==': 2}
    def __init__(self, seed): self.r = random.Random(seed); self.count = 0; self.fns = []

    def number(self, names, d):
        """An expression of type Int as text and as a function of the variables."""
        r = self.r
        if d == 0 or r.random() < .2:
            if names and r.random() < .7: n = r.choice(names); return n, lambda e: e[n]
            v = r.choice([0, 1, 2, 3, 7, 10, 255, 1000, r.randint(-50, 50)]); return str(v), lambda e: v
        k = r.random(); a, fa = self.number(names, d - 1); b, fb = self.number(names, d - 1)
        if k < .3: op = r.choice(['add', 'subtract', 'multiply', 'differ', 'both']); return f'bits.{op}({a}, {b})', lambda e: self.word(op, fa(e), fb(e))
        if k < .5: c, fc = self.truth(names, d - 1); return f'{{ {c} => {a}, {b} }}', lambda e: fa(e) if fc(e) else fb(e)
        if k < .6: return f'(Some({a}) is {{ Some(0) => {b}, Some(n) and n < 9 => n, _ => 4 }})', lambda e: (lambda v: fb(e) if v == 0 else v if v < 9 else 4)(fa(e))
        if k < .7 and self.fns:
            name, f = r.choice(self.fns); return f'{name}({a}, {b})', lambda e: f(fa(e), fb(e))
        if k < .8: return f'half({a})', lambda e: (lambda v: abs(v) // 2 * (1 if v >= 0 else -1))(fa(e))
        if k < .9: return f'pick(({a}, {b}))', lambda e: self.word('subtract', fb(e), fa(e))
        return f'xs_sum(&[{a}, {b}, 1])', lambda e: self.word('add', self.word('add', fa(e), fb(e)), 1)
    def truth(self, names, d):
        a, fa = self.number(names, d); b, fb = self.number(names, d); op = self.r.choice(['<', '<=', '>', '>=', '==', '!='])
        test = {'<': lambda x, y: x < y, '<=': lambda x, y: x <= y, '>': lambda x, y: x > y, '>=': lambda x, y: x >= y, '==': lambda x, y: x == y, '!=': lambda x, y: x != y}[op]
        if a.startswith('{'): a = f'({a})'  # a condition may not start with a block
        t, ft = f'{a} {op} {b}', lambda e: test(fa(e), fb(e))
        if d and self.r.random() < .4:
            u, fu = self.truth(names, d - 1); w = self.r.choice(['and', 'or'])
            return f'({t}) {w} not ({u})', lambda e: (ft(e) and not fu(e)) if w == 'and' else (ft(e) or not fu(e))
        return t, ft
    @staticmethod
    def word(op, a, b):
        v = {'add': a + b, 'subtract': a - b, 'multiply': a * b, 'differ': a ^ b, 'both': a & b}[op] & (1 << 64) - 1
        return v - (1 << 64) if v >> 63 else v

    def lines(self, names, vars, depth, loop):
        """Lines and a function that runs them; it gives 'break', 'continue', ('return', v) or None."""
        r, out, names = self.r, [], names[:]
        def new(): self.count += 1; return f'v{self.count}'
        for _ in range(r.randint(1, 4)):
            k = r.random()
            if k < .25:
                n = new(); t, f = self.number(names, 2); var = r.random() < .6; out.append((f'{"var " if var else ""}{n} = {t}', lambda e, n=n, f=f: e.__setitem__(n, f(e)))); names.append(n)
                if var: vars = vars + [n]
            elif k < .5 and vars: n = r.choice(vars); t, f = self.number(names, 2); out.append((f'{n} := {t}', lambda e, n=n, f=f: e.__setitem__(n, f(e))))
            elif k < .6 and vars: n = r.choice(vars); t, f = self.number(names, 1); out.append((f'bump!(&var {n}, {t})', lambda e, n=n, f=f: e.__setitem__(n, self.word('add', self.word('multiply', e[n], 3), f(e)))))
            elif k < .75 and depth:
                c, fc = self.truth(names, 1); a, fa = self.lines(names, vars, depth - 1, loop); b, fb = self.lines(names, vars, depth - 1, loop)
                out.append((f'if {c} {{\n{a}\n}} else {{\n{b}\n}}', lambda e, fc=fc, fa=fa, fb=fb: fa(e) if fc(e) else fb(e)))
            elif k < .9 and depth:
                n = new(); a, fa = self.lines(names + [n], vars, depth - 1, True); times = r.randint(0, 4)
                def go(e, n=n, fa=fa, times=times):
                    for i in range(times):
                        e[n] = i; got = fa(e)
                        if got == 'break': break
                        if isinstance(got, tuple): return got
                out.append((f'loop {n} in 0..{times} {{\n{a}\n}}', go))
            else:
                c, fc = self.truth(names, 1); how = r.choice(['return'] + ['break', 'continue'] * loop); t, f = self.number(names, 1)
                out.append((f'{c} => {how}{" " + t if how == "return" else ""}', lambda e, fc=fc, how=how, f=f: (('return', f(e)) if how == 'return' else how) if fc(e) else None))
        def run(e):
            for _, f in out:
                got = f(e)
                if got is not None: return got
        return '\n'.join(t for t, _ in out), run

    def function(self, i):
        body, go = self.lines(['a', 'b'], [], 3, False); last, f = self.number(['a', 'b'], 2)
        def call(a, b): e = dict(a=a, b=b); got = go(e); return got[1] if got else f(e)
        text = f'fn_{i} = (a: Int, b: Int) -> Int {{\n{body}\n{last}\n}}'; self.fns.append((f'fn_{i}', call)); return text


def programs(seeds):
    pre = '''half = (n: Int) -> Int { n / 2 }
pick = (p: (Int, Int)) -> Int { (a, b) = p, bits.subtract(b, a) }
bump! = (n: &var Int, by: Int) { n := bits.add(bits.multiply(n, 3), by) }
xs_sum = (xs: &List(Int)) -> Int {
    var out = 0
    loop x in xs { out := bits.add(out, x) }
    out
}
'''
    for seed in seeds:
        w = Wild(seed); text = pre + '\n'.join(w.function(i) for i in range(3))
        yield Case(f'random {seed}', {'main': text}, [(f'{n}({a}, {b})', '=', str(f(a, b))) for n, f in w.fns for a, b in ((0, 1), (7, -3), (1000, 12))], where='programs')


class Owner:
    """Random programs about texts and lists of texts: moved, copied, taken apart, left early. Python values play along."""
    PRE = """Box = Full(List(Text), Text) | Both(Box, Box) | Empty
fill = (xs: List(Text), t: Text) -> Box { xs.size() == 0 => Empty, Full(xs, t) }
spill = (b: Box) -> List(Text) {
    b is {
        Full(xs, t) => {
            var out = xs.copy()
            out.push!(t)
            out
        }
        Both(a, b2) => {
            var out = spill(a.copy())
            loop t in spill(b2.copy()) { out.push!(t) }
            out
        }
        Empty => []
    }
}
first = (xs: List(Text)) -> Option(Text) { xs.get(0) }
add! = (xs: &var List(Text), t: Text) { xs.push!(t) }
whole = (xs: &List(Text)) -> Text {
    var out = ""
    loop x in xs { out := "{out}{x};" }
    out
}
"""
    def __init__(self, seed): self.r, self.count = __import__('random').Random(seed), 0
    def new(self, c): self.count += 1; return f'{c}{self.count}'
    def text(self, e, deep=2):
        """An expression for a text and how to work it out; it may leave the function, which gives None."""
        r, ts, ls = self.r, [n for n in e if n[0] == 't'], [n for n in e if n[0] == 'l']; k = r.random()
        if k < .3 and ts: n = r.choice(ts); return n, lambda v: v[n]
        if k < .5 and deep: a, fa = self.text(e, deep - 1); b, fb = self.text(e, deep - 1); return f'"{{{a}}}{{{b}}}"', lambda v: fa(v) + fb(v)
        if k < .6 and ls: n = r.choice(ls); return f'whole(&{n})', lambda v: ''.join(x + ';' for x in v[n])
        if k < .7 and deep:
            l, fl = self.list(e, deep - 1)
            def go(v):
                got = fl(v)
                if not got: raise Left
                return got[0]
            return f'first({l})?', go
        if k < .8 and deep: a, fa = self.text(e, deep - 1); return f'{{ {a}.size() > 2 => {a}.part(0, 2), "s" }}', lambda v: fa(v)[:2] if len(fa(v)) > 2 else 's'
        w = r.choice(['a', 'bc', '', 'def']); n = r.randint(0, 99); return f'"{w}{{{n}}}"', lambda v: f'{w}{n}'
    def list(self, e, deep=2):
        r, ls = self.r, [n for n in e if n[0] == 'l']; k = r.random()
        if k < .3 and ls: n = r.choice(ls); return f'{n}.copy()', lambda v: v[n][:]
        if k < .5 and deep:
            l, fl = self.list(e, deep - 1); t, ft = self.text(e, deep - 1)
            def go(v): xs = fl(v); s = ft(v); return xs + [s] if xs else []
            return f'spill(fill({l}, {t}))', go
        if k < .65 and deep:
            a, fa = self.list(e, deep - 1); b, fb = self.list(e, deep - 1); x, y = self.new('p'), self.new('p')
            return f'{{ ({x}, {y}) = ({a}, {b}), spill(Both(fill({x}, "x"), fill({y}, "y"))) }}', lambda v: (lambda p, q: (p + ['x'] if p else []) + (q + ['y'] if q else []))(fa(v), fb(v))
        items = [self.text(e, max(0, deep - 1)) for _ in range(r.randint(1, 3))]
        return '[' + ', '.join(t for t, _ in items) + ']', lambda v: [f(v) for _, f in items]
    def lines(self, e, deep, loop):
        """Lines and a function that runs them. Lists named here are `var`s, and one that moves is filled again at once."""
        r, e, out = self.r, e[:], []
        for _ in range(r.randint(2, 5)):
            k = r.random(); ls = [n for n in e if n[0] == 'l']
            if k < .25: n = self.new('t'); t, f = self.text(e); out.append((f'{n} = {t}', lambda v, n=n, f=f: v.__setitem__(n, f(v)))); e.append(n)
            elif k < .45 or not ls: n = self.new('l'); t, f = self.list(e); out.append((f'var {n} = {t}', lambda v, n=n, f=f: v.__setitem__(n, f(v)))); e.append(n)
            elif k < .55: n = r.choice(ls); t, f = self.text(e); out.append((f'add!(&var {n}, {t})', lambda v, n=n, f=f: (lambda s: v[n].append(s))(f(v))))
            elif k < .65:
                n, m = r.choice(ls), self.new('l'); t, f = self.list([x for x in e if x != n])
                def go(v, n=n, m=m, f=f): v[m] = v[n]; v[n] = f(v)
                out.append((f'var {m} = {n}\n{n} := {t}', go)); e.append(m)
            elif k < .7: n = r.choice(ls); out.append((f'_ = {n}.pop!()', lambda v, n=n: (v[n] and v[n].pop(), None)[1]))
            elif k < .82 and deep:
                n = r.choice(ls); s = r.randint(0, 3); a, fa = self.lines(e, deep - 1, loop); b, fb = self.lines(e, deep - 1, loop)
                out.append((f'if {n}.size() > {s} {{\n{a}\n}} else {{\n{b}\n}}', lambda v, n=n, s=s, fa=fa, fb=fb: (fa if len(v[n]) > s else fb)(v)))
            elif k < .94 and deep:
                x = self.new('t'); l, fl = self.list(e); a, fa = self.lines(e + [x], deep - 1, True)
                def go(v, x=x, fl=fl, fa=fa):
                    for one in fl(v):
                        v[x] = one; got = fa(v)
                        if got == 'break': break
                        if isinstance(got, tuple): return got
                out.append((f'loop {x} in ({l}) {{\n{a}\n}}', go))
            else:
                n = r.choice(ls); how = r.choice(['return'] + ['break', 'continue'] * loop); t, f = self.text(e); s = r.randint(1, 4)
                out.append((f'{n}.size() == {s} => {how}{f" Some({t})" if how == "return" else ""}', lambda v, n=n, s=s, how=how, f=f: (('return', f(v)) if how == 'return' else how) if len(v[n]) == s else None))
        def run(v):
            for _, f in out:
                got = f(v); v['steps'] = v.get('steps', 0) + 1
                if v['steps'] > 400 or any(len(x) > 60 or isinstance(x, list) and any(len(y) > 60 for y in x) for x in v.values() if not isinstance(x, int)): raise Big
                if got is not None: return got
        return '\n'.join(t for t, _ in out), run
    def function(self, i):
        body, go = self.lines(['t0'], 3, False); last, f = self.text(['t0'])
        def call(a):
            v = {'t0': a}
            try: got = go(v); return got[1] if got else f(v)
            except Left: return None
        return f'own_{i} = (t0: Text) -> Option(Text) {{\n{body}\nSome({last})\n}}', call
class Left(Exception): pass
class Big(Exception):
    """A program whose values keep growing. Texts that double in a loop would fill the memory of the machine, so it is left out."""


def owners(seeds):
    for seed in seeds:
        w = Owner(seed); fns = [w.function(i) for i in range(2)]; quoted = lambda x: 'None' if x is None else f'Some("{x}")'
        try: asks = [(f'own_{i}("{a}")', '=', quoted(f(a))) for i, (_, f) in enumerate(fns) for a in ('', 'xyz')]
        except Big: continue
        yield Case(f'owner {seed}', {'main': Owner.PRE + '\n'.join(t for t, _ in fns)}, asks, where='owners')


# Pieces of about the same size, so they can be made and judged side by side.
PIECES = [(f, ()) for f in (arithmetic, expressions, precedence, characters, choices, leaving, lending, moving)] + [(programs, (range(i, 1500, 50),)) for i in range(50)] + [(owners, (range(i, 600, 20),)) for i in range(20)]
