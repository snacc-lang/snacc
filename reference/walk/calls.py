"""Calls of functions, written and built in."""
import check
from .built import BUILT, copy, pop, push, replace
from .scope import Scope
from .system import Files, Input, Output, System
from .values import *


class Calls:
    # Calls.
    def module(self, e, scope): return self.home.uses.get(e.name) if e.kind == 'name' and not scope.find(e.name) else None
    def type_named(self, e, scope):
        d = self.home.kind(e.name) if e.kind == 'kind' else m.kinds.get(e.name) if e.kind == 'part' and (m := self.module(e.of, scope)) else None
        return d.members['='].decl if d and d.shape == 'alias' else d
    def code(self, m): return Function(m.node.value, m.block.home)
    def on(self, m, v, args):
        """Calls a function of a type on a value."""
        me = (v if isinstance(v, Cell) else Cell(lambda: v, None)) if m.how == '&var' else at(v)
        return self.call(self.code(m), [('', me)] + args)
    def _call(self, e, scope):
        f = e.of
        if f.kind == 'kind' and f.name == 'Shared': return Shared(self.value(e.items[0][1], scope))
        if 'decl' in e.parts: return self.make(e, e.items, scope)
        if f.kind == 'part' and not self.module(f.of, scope) and not (f.of.kind == 'name' and f.of.name == 'bits') and not self.type_named(f.of, scope):
            simple = f.of.kind in ('name', 'part', 'index'); c = self.place(f.of, scope) if simple else None
            v = c if simple else self.value(f.of, scope)
            if f.name == 'copy' and not e.items: v = at(v); return v if isinstance(v, Shared) else copy(v)
            inner = at(v)
            if isinstance(inner, (Group, Kind)) and f.name in inner.names: return self.call(self.part(inner, f.name), self.args(e, scope))
            if f.parts.get('member'): return self.on(f.parts['member'], v, self.args(e, scope))
            return self.method(v, f.name, self.args(e, scope))
        return self.call(self.value(f, scope), self.args(e, scope))
    def args(self, e, scope):
        return list(zip((n for n, _ in e.items), self.each([x for _, x in e.items], scope)))
    def each(self, items, scope):
        """The values of several, for whatever takes them together. `&x` says which name is meant, and that is looked at when all are there."""
        out = [self.value(x, scope) for x in items]
        return [self.value(x, scope) if x.kind == 'lend' and x.of.kind == 'name' else v for v, x in zip(out, items)]

    def method(self, v, name, args):
        args = [a if isinstance(a, tuple) else ('', a) for a in args]; inner = at(v)
        if isinstance(inner, System): return inner.do(name, *[at(a) for _, a in sorted(args, key=lambda a: a[0] == 'arguments')])
        if isinstance(inner, Output): return inner.do(name, *[at(a) for _, a in args])
        if isinstance(inner, Files): return inner.do(name, *[at(a) for _, a in sorted(args, key=lambda a: a[0] == 'bytes')])
        if isinstance(inner, Input): return [Byte(b) for b in inner.read()]
        if isinstance(inner, Kind) and (inner.decl.home is not check.CORE or inner.decl is check.FAULT):
            return self.on(inner.decl.members[name], v, args)
        if name == 'value' and isinstance(inner, Shared): return inner.value
        if name == 'push!': return push(v, args[0][1])
        if name == 'pop!': return pop(v)
        if name == 'pushed': return [*inner, args[0][1]]
        names = {'part': ('from', 'to'), 'swap!': ('one', 'other')}.get(name)
        if names and args[0][0]: args = sorted(args, key=lambda a: names.index(a[0]))
        return BUILT[name](inner, *[at(a) for _, a in args])

    def call(self, f, args):
        f = at(f)
        if f is replace:
            order = ('place', 'new'); found = {n or order[i]: a for i, (n, a) in enumerate(args)}; return replace(found['place'], at(found['new']))
        if not isinstance(f, Function): return f(*[at(a) for _, a in args])
        names = [p.name for p in f.node.params]; scope = Scope(f.around)
        for i, (n, v) in enumerate(args): scope.names[n or names[i]] = v
        try: return type(self)(self.world, f.home).block(f.node.body, scope)
        except Return as r: return r.value
