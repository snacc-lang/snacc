"""Whether two types agree, and whether a type fits an interface."""
from kinds import *
from .built import built


class Agreement:
    # Making types agree.
    def same(self, a, b):
        a, b = plain(a), plain(b)
        if a is b: return True
        if isinstance(a, Var) or isinstance(b, Var):
            if not isinstance(a, Var): a, b = b, a
            if holds(b, lambda x: x is a): return False
            a.link = b; return True
        if type(a) is not type(b): return False
        if isinstance(a, (Named, Any)): return a.decl is b.decl and all(map(self.same, a.args, b.args))
        if isinstance(a, Group): return (a.names == b.names or not a.names or not b.names) and len(a.types) == len(b.types) and all(map(self.same, a.types, b.types))
        if isinstance(a, Fun): return len(a.params) == len(b.params) and all(map(self.same, a.params, b.params)) and self.same(a.gives, b.gives)
        if isinstance(a, Ref): return a.var == b.var and self.same(a.of, b.of)
        return a == b
    def agree(self, have, want, at):
        have, want = plain(have), plain(want)
        if isinstance(have, Never): return want
        if isinstance(want, Any) and not isinstance(have, Var) and not (isinstance(have, Any) and have.decl is want.decl): self.can_be_any(want.decl, at); self.fits_interface(have, want.decl, want.args, at); return want
        if isinstance(have, Ref) and isinstance(want, Ref) and have.var and not want.var: have = Ref(False, have.of)
        if self.same(have, want): return want
        hint = '; write &' if isinstance(want, Ref) and not isinstance(have, Ref) else ''
        self.refuse('type.mismatch', f'{show(want)} is needed here, this is {show(have)}{hint}', at)

    def can_be_any(self, decl, at):
        """Behind `any` nobody knows which type stands there, so no function may speak of it."""
        decl.home.fill(decl)
        for name, m in decl.members.items():
            if replace(m.type, {'Self': UNIT}) != m.type: self.refuse('type.interface', f'{name} of {decl.name} speaks of Self, so no value can be any {decl.name}', at)
    def fits_interface(self, t, decl, args, at):
        t = plain(t); decl.home.fill(decl)
        if isinstance(t, Var): return self.refuse('type.unclear', 'say what type this is', at)
        by = {n: a for (n, _), a in zip(decl.of, args)}; by['Self'] = t
        if isinstance(t, (Rigid, Any)) and (t.bound if isinstance(t, Rigid) else t.decl) is decl: return
        for name, m in decl.members.items():
            have = self.member(t, name)
            if not have or have.how != m.how or have.of or not self.same(have.type, replace(m.type, by)): self.refuse('type.interface', f'{show(t)} does not fit {decl.name}: it needs {name}: {show(replace(m.type, by))}', at)

    def member(self, t, name):
        t = plain(t)
        if isinstance(t, Named) and t.decl.home:
            t.decl.home.fill(t.decl); m = t.decl.members.get(name); by = {n: a for (n, _), a in zip(t.decl.of, t.args)}
        elif isinstance(t, (Rigid, Any)):
            d = t.bound if isinstance(t, Rigid) else t.decl
            if not d: return None
            d.home.fill(d); m = d.members.get(name); by = {'Self': t, **({n: a for (n, _), a in zip(d.of, t.args)} if isinstance(t, Any) else {})}
        elif isinstance(t, Named): return built(self.file.core, t, name)
        else: return None
        if not m: return built(self.file.core, t, name) if isinstance(t, Named) else None
        return Member(m.how, m.names, replace(m.type, by), m.of)

    def could(self, a, b):
        """Whether two types can agree, without deciding anything."""
        a, b = plain(a), plain(b)
        if isinstance(a, Var) or isinstance(b, Var): return True
        if type(a) is not type(b): return False
        if isinstance(a, (Named, Any)): return a.decl is b.decl and all(map(self.could, a.args, b.args))
        if isinstance(a, Group): return len(a.types) == len(b.types) and all(map(self.could, a.types, b.types))
        return a == b

    def fresh(self, t, names, of, home, at):
        if not names: return t
        by = {n: Var() for n in names}
        for n, bound in of:
            if bound: self.later(by[n], home.kind(bound), at)
        return replace(t, by)
    def later(self, var, decl, at): self.wants = getattr(self, 'wants', []); self.wants.append((var, decl, at))
    def settle(self):
        for v, d, at in getattr(self, 'wants', []): self.fits_interface(v, d, (), at)
        self.wants = []
