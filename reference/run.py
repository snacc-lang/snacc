"""Runs a checked snacc program by walking it: the judge of what a program means. It trusts reference/check.py."""
import itertools, sys, threading
from dataclasses import dataclass, field
import check
from check import Refused

LOW, HIGH, BITS = -(1 << 63), (1 << 63) - 1, (1 << 64) - 1


class Stop(Exception):
    def __init__(self, code, text=''): super().__init__(f'{code}: {text}'); self.code, self.text = code, text
class Return(Exception):
    def __init__(self, value): self.value = value
class Break(Exception): pass
class Continue(Exception): pass


class Byte(int): pass
@dataclass
class Group: names: tuple; values: list
@dataclass
class Kind:
    name: str; decl: object; values: list = field(default_factory=list); names: tuple = ()
    def __eq__(self, o): return self.name == o.name and self.values == o.values
@dataclass
class Shared: value: object
@dataclass
class Function: node: object; home: object; around: object = None
class Cell:
    """What a &var points at."""
    def __init__(self, get, set): self.get, self.set = get, set
    def __eq__(self, o): return self.get() == at(o)

def at(v):
    while isinstance(v, (Cell, Shared)): v = v.get() if isinstance(v, Cell) else v.value
    return v
def cell(v): return v.get() if isinstance(v, Cell) else v

UNIT = Group((), [])
OPTION, RESULT = check.CORE.kinds['Option'], check.CORE.kinds['Result']
NONE, some = Kind('None', OPTION), lambda v: Kind('Some', OPTION, [v], ('',))


def wrap(n): n &= BITS; return n - (1 << 64) if n >> 63 else n
def fit(n, byte=False):
    if not (0 <= n < 256 if byte else LOW <= n <= HIGH): raise Stop('number.overflow', 'the result does not fit')
    return Byte(n) if byte else n
def divide(a, b):
    if b == 0: raise Stop('number.zero', 'division by zero')
    q = abs(a) // abs(b); return q if (a < 0) == (b < 0) else -q
def remainder(a, b):
    if b == 0: raise Stop('number.zero', 'division by zero')
    r = abs(a) % abs(b); return r if a >= 0 else -r
def shift(n):
    if not 0 <= n < 64: raise Stop('number.shift', 'a shift goes from 0 to 63')
    return n
def halt(t): raise Stop('stop', t.decode(errors='replace'))

ARITHMETIC = {'+': lambda a, b: a + b, '-': lambda a, b: a - b, '*': lambda a, b: a * b, '/': divide, '%': remainder}
COMPARE = {'<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b}
WORDS = {'both': lambda a, b: a & b, 'either': lambda a, b: a | b, 'differ': lambda a, b: a ^ b, 'flip': lambda a: ~a,
         'shift_left': lambda a, b: wrap(a << shift(b)), 'shift_right': lambda a, b: wrap((a & BITS) >> shift(b)),
         'add': lambda a, b: wrap(a + b), 'subtract': lambda a, b: wrap(a - b), 'multiply': lambda a, b: wrap(a * b)}


def item(xs, i):
    if not 0 <= i < len(xs): raise Stop('list.outside', f'there is no item {i} in {len(xs)}')
    return Byte(xs[i]) if isinstance(xs, bytes) else xs[i]
def part(t, a, b):
    if not 0 <= a <= b <= len(t): raise Stop('list.outside', f'{a}..{b} is not inside {len(t)}')
    return t[a:b]
def copy(v):
    if isinstance(v, list): return [copy(x) for x in v]
    if isinstance(v, Group): return Group(v.names, [copy(x) for x in v.values])
    if isinstance(v, Kind): return Kind(v.name, v.decl, [copy(x) for x in v.values], v.names)
    return v
def text(v): return v if isinstance(v, bytes) else bytes(v) if isinstance(v, list) else str(v if isinstance(v, bool) else int(v)).encode()
def push(c, x): c.get().append(x); return UNIT
def pop(c): xs = c.get(); return some(xs.pop()) if xs else NONE
get = lambda xs, i: some(item(xs, i)) if 0 <= i < len(xs) else NONE
BUILT = {'text': text, 'byte': lambda n: some(Byte(n)) if 0 <= n < 256 else NONE, 'int': int, 'less': lambda a, b: a < b, 'size': len, 'get': get, 'part': part}
def show(v):
    """A value as it would be written, for reports."""
    v = at(v); many = lambda names, vs: '(' + ', '.join((n + ' = ' if n else '') + show(x) for n, x in zip(names or [''] * len(vs), vs)) + ')'
    if isinstance(v, bytes): return '"' + v.decode(errors='backslashreplace').replace('\n', '\\n') + '"'
    if isinstance(v, list): return '[' + ', '.join(map(show, v)) + ']'
    if isinstance(v, Group): return many(v.names, v.values)
    if isinstance(v, Kind): return v.name + (many(v.names, v.values) if v.values else '')
    return str(v if isinstance(v, bool) else int(v)) if isinstance(v, int) else f'<{type(v).__name__}>'


class Scope:
    __slots__ = ('names', 'up')
    def __init__(self, up, names=None): self.names, self.up = {} if names is None else names, up
    def find(self, name):
        s = self
        while s:
            if name in s.names: return s
            s = s.up


class World:
    """One run: values of files, worked out when first needed, and a limit on steps."""
    def __init__(self, steps=None): self.values, self.steps = {}, steps
    def of(self, file, name):
        if (file, name) not in self.values: self.values[file, name] = Runner(self, file).value(file.values[name].value, Scope(None))
        return self.values[file, name]


class Runner:
    def __init__(self, world, home): self.world, self.home = world, home

    def block(self, node, up):
        scope, value = Scope(up), UNIT
        for line in node.lines:
            k, value = line.kind, UNIT
            if self.world.steps is not None:
                self.world.steps -= 1
                if self.world.steps < 0: raise Stop('steps', 'this program does not end')
            if k == 'arm':
                inner = Scope(scope)
                if self.test(line.test, inner): return self.value(line.value, inner)
            elif k == 'define':
                v = self.looked(line.value, scope) if line.left.kind not in ('bind', 'any') else self.value(line.value, scope); found = {}
                if not self.fits(line.left, v, found): return self.value(line.otherwise, scope)
                scope.names.update(found)
            elif k == 'variable': scope.names[line.name] = self.value(line.value, scope)
            elif k == 'change': self.change(line, scope)
            elif k == 'if':
                while line:
                    inner = Scope(scope)
                    if self.test(line.test, inner): self.block(line.body, inner); break
                    line = line.other
                    if line and line.kind == 'block': self.block(line, scope); break
            elif k in ('loop', 'each'): self.loop(line, scope)
            else: value = self.value(line, scope)
        return value

    def change(self, line, scope): v = self.value(line.value, scope); self.place(line.place, scope).set(v)

    def loop(self, line, scope):
        def once(inner):
            try: self.block(line.body, inner)
            except Continue: pass
        try:
            if line.kind == 'loop':
                while True:
                    inner = Scope(scope)
                    if line.test and not self.test(line.test, inner): return
                    once(inner)
            for x in self.walk(line.over, scope): once(Scope(scope, {line.name: x}))
        except Break: pass

    def walk(self, e, scope):
        if e.kind == 'range': return range(at(self.value(e.a, scope)), at(self.value(e.b, scope)))
        v = self.value(e, scope) if e.kind == 'lend' else self.looked(e, scope); inner = at(v)
        if isinstance(inner, bytes): return map(Byte, inner)
        if isinstance(inner, list): return [self.item_cell(v, i) for i in range(len(inner))] if isinstance(v, Cell) and e.kind == 'lend' else list(inner)
        if not isinstance(v, Cell): box = [v]; v = Cell(lambda: box[0], lambda x: box.__setitem__(0, x))
        return self.walker(v)
    def walker(self, c):
        while (got := self.method(c, 'next!', [])).name == 'Some': yield got.values[0]

    # Places.
    def place(self, e, scope):
        if e.kind == 'name':
            s = scope.find(e.name)
            if not s: v = self.value(e, scope); return Cell(lambda: v, None)
            v = s.names[e.name]
            return v if isinstance(v, Cell) else Cell(lambda: s.names[e.name], lambda x: s.names.__setitem__(e.name, x))
        if e.kind not in ('part', 'index') or e.kind == 'part' and self.module(e.of, scope): v = self.value(e, scope); return v if isinstance(v, Cell) else Cell(lambda: v, None)
        outer = self.place(e.of, scope)
        c = self.item_cell(outer, at(self.value(e.which, scope))) if e.kind == 'index' else self.part_cell(outer, e.name)
        v = c.get(); return v if isinstance(v, Cell) else c
    def item_cell(self, outer, i): item(at(outer), i); return Cell(lambda: at(outer)[i], lambda x: at(outer).__setitem__(i, x))
    def part_cell(self, outer, name):
        def put(x): g = at(outer); i = g.names.index(name); vs = [*g.values[:i], x, *g.values[i + 1:]]; outer.set(Kind(g.name, g.decl, vs, g.names) if isinstance(g, Kind) else Group(g.names, vs))
        return Cell(lambda: self.part(at(outer), name), put)
    def part(self, v, name): return v.values[v.names.index(name)]

    # Values.
    def value(self, e, scope):
        v = getattr(self, '_' + e.kind)(e, scope)
        return at(v) if e.parts.get('read') else v
    def looked(self, e, scope): return self.value(e, scope)
    def test(self, e, scope):
        """A condition whose names land in this scope."""
        if e.kind == 'and': return self.test(e.a, scope) and self.test(e.b, scope)
        if e.kind == 'fits':
            found = {}
            if not self.fits(e.pattern, self.looked(e.value, scope), found): return False
            scope.names.update(found); return True
        return at(self.value(e, scope))
    def _and(self, e, scope): return self.test(e, Scope(scope))
    _fits = _and
    def _parens(self, e, scope): return self.test(e.of, Scope(scope))
    def _not(self, e, scope): return not self.test(e.a, Scope(scope))
    def _or(self, e, scope): return self.test(e.a, Scope(scope)) or self.test(e.b, Scope(scope))
    def _block(self, e, scope): return self.block(e, scope)
    def _number(self, e, _): return Byte(e.value) if e.parts.get('byte') else e.value
    def _character(self, e, _): return Byte(e.value)
    def _text(self, e, scope): return b''.join(p if isinstance(p, bytes) else self.method(self.block(p, scope), 'text', []) for p in e.value)
    def _function(self, e, scope): return Function(e, self.home, scope)
    def _list(self, e, scope): return [self.value(x, scope) for x in e.items]
    def _group(self, e, scope): return Group(tuple(n for n, _ in e.items if n), [self.value(x, scope) for _, x in e.items])
    def _return(self, e, scope): raise Return(self.value(e.value, scope) if e.value else UNIT)
    def _break(self, e, _): raise Break
    def _continue(self, e, _): raise Continue
    def _lend(self, e, scope): return self.place(e.of, scope) if e.var else at(self.value(e.of, scope)) if not isinstance(self.value(e.of, scope) if e.of.kind == 'name' else None, Shared) else at(self.value(e.of, scope))
    def _name(self, e, scope):
        s = scope.find(e.name)
        if s: return s.names[e.name]
        return halt if e.name == 'stop' else self.world.of(self.home, e.name)
    def _kind(self, e, _): return self.make(e, [])
    def make(self, e, items, scope=None):
        d, name = e.parts['decl'], e.parts['real']
        if d.name == 'Bool' and d.home is check.CORE: return name == 'True'
        names = e.parts.get('names', ()); vs = [None] * len(items)
        for i, (n, x) in enumerate(items): vs[names.index(n) if n else i] = self.value(x, scope)
        return Kind(name, d, vs, names)
    def _negate(self, e, scope): v = at(self.value(e.a, scope)); return fit(-v) if isinstance(v, int) else self.method(v, 'negate', [])
    def _operator(self, e, scope):
        a, b, op = at(self.value(e.a, scope)), at(self.value(e.b, scope)), e.op
        if op in ('==', '!='): return (a == b) == (op == '==')
        if isinstance(a, int): return fit(ARITHMETIC[op](a, b), isinstance(a, Byte)) if op in ARITHMETIC else COMPARE[op](a, b)
        if isinstance(a, bytes): return COMPARE[op](a, b)
        if op in ARITHMETIC: return self.method(a, check.OPERATORS[op], [b])
        less = lambda x, y: at(self.method(x, 'less', [y]))
        return {'<': lambda: less(a, b), '>': lambda: less(b, a), '<=': lambda: not less(b, a), '>=': lambda: not less(a, b)}[op]()
    def _index(self, e, scope): v = at(self.value(e.of, scope)); return item(v, at(self.value(e.which, scope)))
    def _part(self, e, scope):
        m = self.module(e.of, scope)
        if m: return self.make(e, []) if e.name[0].isupper() else self.world.of(m, e.name)
        if e.of.kind == 'name' and e.of.name == 'bits': return WORDS[e.name]
        if (d := self.type_named(e.of, scope)): return self.own(d, e.name)
        return self.part(at(self.value(e.of, scope)), e.name)
    def _pass(self, e, scope):
        v = at(self.value(e.of, scope))
        if v.name in ('Some', 'Ok'): return v.values[0]
        raise Return(v)
    def _choose(self, e, scope):
        v = self.looked(e.value, scope)
        for c in e.choices:
            inner = Scope(scope)
            if self.fits(c.pattern, v, inner.names) and (not c.test or self.test(c.test, inner)):
                if c.value.kind == 'change': self.change(c.value, inner); return UNIT
                return self.value(c.value, inner)
        raise AssertionError('the checker let an uncovered case through')

    def fits(self, p, v, found):
        k = p.kind
        if k == 'any': return True
        if k == 'bind': found[p.name] = v; return True
        if k == 'ways':
            for w in p.ways:
                mine = {}
                if self.fits(w, v, mine): found.update(mine); return True
            return False
        inner = at(v)
        if k == 'literal': return inner == p.value
        if k == 'shape':
            if isinstance(inner, bool): return p.real == str(inner)
            if inner.name != p.real: return False
        for i, (_, x) in zip(p.parts.get('order', ()), p.items or ()):
            if not self.fits(x, self.inner_cell(v, i) if isinstance(v, Cell) and self.lent(v) else inner.values[i], found): return False
        return True
    def lent(self, v): return getattr(v, 'set', None) is not None
    def inner_cell(self, outer, i):
        def put(x): g = at(outer); vs = [*g.values[:i], x, *g.values[i + 1:]]; outer.set(Kind(g.name, g.decl, vs, g.names) if isinstance(g, Kind) else Group(g.names, vs))
        return Cell(lambda: at(outer).values[i], put)

    # Calls.
    def module(self, e, scope): return self.home.uses.get(e.name) if e.kind == 'name' and not scope.find(e.name) else None
    def type_named(self, e, scope):
        d = self.home.kind(e.name) if e.kind == 'kind' else m.kinds.get(e.name) if e.kind == 'part' and (m := self.module(e.of, scope)) else None
        return d.members['='].decl if d and d.shape == 'alias' else d
    def own(self, d, name): return Function(next(m.value for m in d.node.members if m.name == name), d.home)
    def _call(self, e, scope):
        f = e.of
        if f.kind == 'kind' and f.name == 'Shared': return Shared(self.value(e.items[0][1], scope))
        if 'decl' in e.parts: return self.make(e, e.items, scope)
        if f.kind == 'part' and not self.module(f.of, scope) and not (f.of.kind == 'name' and f.of.name == 'bits') and not self.type_named(f.of, scope):
            simple = f.of.kind in ('name', 'part', 'index'); c = self.place(f.of, scope) if simple else None
            v = c if simple else self.value(f.of, scope)
            if f.name == 'copy' and not e.items: v = cell(v); return v if isinstance(v, Shared) else copy(v)
            inner = at(v)
            if isinstance(inner, (Group, Kind)) and f.name in inner.names: return self.call(self.part(inner, f.name), self.args(e, scope))
            return self.method(v, f.name, self.args(e, scope))
        return self.call(self.value(f, scope), self.args(e, scope))
    def args(self, e, scope):
        out = [(n, self.value(x, scope)) for n, x in e.items]
        # `&x` says which name is meant, and that is looked at when the call starts.
        return [(n, self.value(x, scope)) if x.kind == 'lend' and x.of.kind == 'name' else (n, v) for (n, v), (_, x) in zip(out, e.items)]

    def method(self, v, name, args):
        args = [a if isinstance(a, tuple) else ('', a) for a in args]; inner = at(v)
        if isinstance(inner, Output): return inner.do(name, at(args[0][1]))
        if isinstance(inner, Input): return [Byte(b) for b in inner.read()]
        if isinstance(inner, Kind) and inner.decl.home is not check.CORE:
            f = self.own(inner.decl, name); how = f.node.params[0].how
            if how == '&var': me = v if isinstance(v, Cell) else Cell(lambda: v, None)
            else: me = inner
            return self.call(f, [('', me)] + args)
        if name == 'push!': return push(v, args[0][1])
        if name == 'pop!': return pop(v)
        names = {'part': ('from', 'to')}.get(name)
        if names and args[0][0]: args = sorted(args, key=lambda a: names.index(a[0]))
        return BUILT[name](inner, *[at(a) for _, a in args])

    def call(self, f, args):
        f = at(f)
        if not isinstance(f, Function): return f(*[at(a) for _, a in args])
        names = [p.name for p in f.node.params]; scope = Scope(f.around)
        for i, (n, v) in enumerate(args): scope.names[n or names[i]] = v
        try: return Runner(self.world, f.home).block(f.node.body, scope)
        except Return as r: return r.value


TRIED = {'Int': [LOW, LOW + 1, -256, -3, -2, -1, 0, 1, 2, 3, 7, 8, 255, 1 << 32, HIGH - 1, HIGH], 'Byte': [Byte(n) for n in (0, 1, 2, 3, 127, 128, 254, 255)], 'Bool': [False, True]}
def disprove(home):
    """Refuses rules that a few hard values show to be wrong. Only the compiler proves the others."""
    def outcome(e, scope):
        try: return 'gives', at(Runner(World(), home).value(e, scope))
        except Stop as s: return 'stops', s.code
    for n in home.tree.items:
        if n.kind != 'rule': continue
        arm = n.body.lines[0]
        for values in itertools.product(*[TRIED[p.type.path[-1]] for p in n.params]):
            names = {p.name: v for p, v in zip(n.params, values)}; a, b = outcome(arm.test, Scope(None, dict(names))), outcome(arm.value, Scope(None, dict(names)))
            if a != b: raise Refused('rule.wrong', f'with {", ".join(f"{k} = {show(v)}" for k, v in names.items())} the left {a[0]} {show(a[1]) if a[0] == "gives" else a[1]} and the right {b[0]} {show(b[1]) if b[0] == "gives" else b[1]}', n.at)


class Output:
    def __init__(self, write): self.send = write
    def do(self, name, v): self.send(v if name == 'print' else bytes(v)); return UNIT
class Input:
    def __init__(self, read): self.read = read
def system(out, error, read): return Group(('out', 'error', 'input'), [Output(out), Output(error), Input(read)])


def deep(work):
    """Run with a stack deep enough for recursive programs."""
    box = {}
    def go():
        try: box['value'] = work()
        except BaseException as e: box['error'] = e
    sys.setrecursionlimit(200_000); threading.stack_size(512 << 20)
    t = threading.Thread(target=go); t.start(); t.join()
    if 'error' in box: raise box['error']
    return box['value']


def main():
    from pathlib import Path
    path = Path(sys.argv[1]); files = {str(p.relative_to(path.parent).with_suffix('')): p.read_text() for p in path.parent.rglob('*.sn')}
    def go():
        f = check.load(files, path.stem); disprove(f); s = system(sys.stdout.buffer.write, sys.stderr.buffer.write, sys.stdin.buffer.read)
        return at(Runner(w := World(), f).call(w.of(f, 'main'), [('', s)]))
    try: code = deep(go)
    except Refused as e: sys.exit(f'{path.parent / e.file}.sn:{e}')
    except Stop as e: sys.stdout.flush(); sys.stderr.write(f'stopped: {e.text} [{e.code}]\n'); sys.exit(101)
    sys.stdout.flush(); sys.exit(code if isinstance(code, int) else 0)


if __name__ == '__main__': main()
