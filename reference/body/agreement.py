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
        if isinstance(want, Any) and not isinstance(have, Var) and not (isinstance(have, Any) and have.decl is want.decl): 
            self.can_be_any(want.decl, at); self.fits_interface(have, want.decl, want.args, at)
            # Nobody sees any more what is in it.
            self.owned(have, at)
            return want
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
        # What is known to fit does, when it is for the same types.
        for x in t.bounds if isinstance(t, Rigid) else (t,) if isinstance(t, Any) else ():
            if x.decl is decl and all([self.same(a, b) for a, b in zip(x.args, args)]): return
        if decl is self.file.kind('Equal') and decl.home.name == 'core':
            if unequal(t): self.refuse('type.equal', f'{show(t)} cannot be compared', at)
            return
        if decl is self.file.kind('Alternatives') and decl.home.name == 'core':
            if not isinstance(t, Named) or t.decl.shape != 'either': self.refuse('type.alternatives', f'{show(t)} has no alternatives', at)
            return
        for name, m in decl.members.items():
            if name == 'copy' and m.how == '&' and not m.type.params:
                if self.same(Fun((), t), replace(m.type, by)): continue
                have = None
            else:
                have = self.member(t, name, at)
                if have and name[0] == '_' and have.node and have.block.home is not decl.home: self.refuse('name.private', f'{name} is private to its file', at)
            if not have or have.how != m.how or have.of or not self.same(have.type, replace(m.type, by)): self.refuse('type.interface', f'{show(t)} does not fit {decl.name}: it needs {name}: {show(replace(m.type, by))}', at)

    def reach(self, d, name, at):
        """What starts with _ is used in its own file only."""
        if name.startswith('_') and (d.home or self.file.core) is not self.file: self.refuse('name.private', f'{name} is private to the file of {d.name}', at)
    def member(self, t, name, at, called=False):
        """What a type has under this name. A call also sees what this file and those it uses add."""
        t = plain(t)
        if isinstance(t, Named):
            d = t.decl
            if d.home: d.home.fill(d)
            m = self.file.added.get((d, name)) if name[0] == '_' else None
            if m: called = True
            m = m or d.members.get(name) if d.home else m or built(self.file.core, t, name)
            if not m and d.home: m = built(self.file.core, t, name)
            if m and (d, name) not in self.file.added: self.reach(d, name, at)
            elif not m and called: m = self.added(d, name, at)
            if not m or not m.block: return m
            by = {n: a for (n, _), a in zip(m.block.of, t.args)}
            if isinstance(m.block, Block):
                if not alike(replace(m.block.me, by), t): return None
                self.same(replace(m.block.me, by), t)
                m.block.home.wish(self, m.block, by, at)
            self.uses(m.block.home, m.node, m.block, by, at)
            return Member(m.how, m.names, replace(m.type, by), m.of, m.node, m.block, m.type)
        elif isinstance(t, (Rigid, Any)):
            for x in t.bounds if isinstance(t, Rigid) else (t,):
                d = x.decl; d.home.fill(d); m = d.members.get(name); by = {'Self': t, **{n: a for (n, _), a in zip(d.of, x.args)}}
                if m: break
            else: return None
        else: return None
        if m: self.reach(d, name, at)
        return m and Member(m.how, m.names, replace(m.type, by), m.of, m.node)
    def added(self, d, name, at):
        near = [f for f in (self.file, *self.file.uses.values()) if (d, name) in f.added]; found = {id(f): f.added[d, name] for f in near if f is self.file or name[0] != '_'}
        if near and not found: self.refuse('name.private', f'{name} is private to its file', at)
        if len(found) > 1: self.refuse('name.twice', f'two files give {d.name} a {name}', at)
        return next(iter(found.values()), None)

    def named(self, f, name, at):
        """The type of what a file defines, with type parameters of its own for this use."""
        t, of = f.value(name, at.at); node = f.values[name]; t = self.fresh(t, of, node.of, f, at)
        if of: self.uses(f, node, None, dict(zip(of, at.made)), at)
        return t
    def fresh(self, t, names, of, home, at, outer={}):
        if not names: return t
        by = {n: Var() for n in names}; self.inner += [(v, at) for v in by.values()]
        if hasattr(at, 'parts'): at.parts['made'] = tuple(by.values())
        for n, bounds in of:
            for x in bounds: self.later(by[n], home.face(x, {**outer, **by}), at)
        return replace(t, {**outer, **by})
    def later(self, var, face, at): self.wants = getattr(self, 'wants', []); self.wants.append((var, face, at))
    def settle(self, last=False):
        """Checks the bounds whose types are known by now. At the end of a body that has to be all of them."""
        now, self.wants = getattr(self, 'wants', []), []
        for v, d, at in now:
            # Whether something can be compared is only known when all of it is.
            waits = isinstance(plain(v), Var) or d.decl.name == 'Equal' and d.decl.home.name == 'core' and holds(plain(v), lambda x: isinstance(x, Var))
            if waits and not last: self.wants.append((v, d, at))
            else:
                # What was granted once is not asked again.
                known = not holds(plain(v), lambda x: isinstance(x, Var)) and (settled(v), settled(d))
                if known and known in self.granted: continue
                if known: self.granted.add(known)
                self.fits_interface(v, d.decl, d.args, at)
        # One wish can bring others, like that of a list for its items.
        if last and self.wants: self.settle(last)
