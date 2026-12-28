"""The value of each kind of expression."""
import check
from .built import *
from .scope import Scope
from .values import *


class Expressions:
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
    def _list(self, e, scope): return self.each(e.items, scope)
    def _group(self, e, scope): return Group(tuple(n for n, _ in e.items if n), self.each([x for _, x in e.items], scope))
    def _return(self, e, scope): raise Return(self.value(e.value, scope) if e.value else UNIT)
    def _break(self, e, _): raise Break
    def _continue(self, e, _): raise Continue
    def _lend(self, e, scope): return self.place(e.of, scope) if e.var else at(self.value(e.of, scope))
    def _name(self, e, scope):
        s = scope.find(e.name)
        if s: return s.names[e.name]
        return PROVIDED.get(e.name) or self.world.of(self.home, e.name)
    def _kind(self, e, _): return self.make(e, [])
    def make(self, e, items, scope=None):
        d, name = e.parts['decl'], e.parts['real']
        if d.name == 'Bool' and d.home is check.CORE: return name == 'True'
        names = e.parts.get('names', ()); vs = [None] * len(items)
        for i, ((n, _), v) in enumerate(zip(items, self.each([x for _, x in items], scope))): vs[names.index(n) if n else i] = v
        return Kind(name, d, vs, names)
    def _negate(self, e, scope): v = at(self.value(e.a, scope)); return fit(-v) if isinstance(v, int) else self.method(v, 'negate', [])
    def _operator(self, e, scope):
        return self.operate(e.op, at(self.value(e.a, scope)), at(self.value(e.b, scope)))
    def operate(self, op, a, b):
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
        if (d := self.type_named(e.of, scope)): return self.code(e.parts['member'])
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
