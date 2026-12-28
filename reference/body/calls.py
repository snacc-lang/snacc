"""Calls, what is built by one, and the names behind a dot."""
from kinds import *
from .built import BITS


class Calls:
    def _part(self, e, want):
        path = self.module(e.of)
        if path:
            if e.name.startswith('_'): self.refuse('name.private', f'{e.name} is private to its file', e)
            if e.name[0].isupper(): return self.alternative(path.alternatives.get(e.name), e.name, e)
            if e.name not in path.values: self.refuse('name.unknown', f'{e.name} is not defined there', e)
            return self.named(path, e.name, e), []
        if self.bits(e): 
            if e.name not in BITS: self.refuse('name.unknown', f'{e.name} is not in bits', e)
            if e.name in ('hash', 'which'): t = Var(); self.later(t, Any(self.file.kind({'hash': 'Equal', 'which': 'Alternatives'}[e.name]), ()), e); return Fun((Ref(False, t),), Int), []
            return BITS[e.name], []
        d = self.type_named(e.of)
        if d:
            m = d.members.get(e.name) or self.added(d, e.name, e)
            if not m or m.how is not None: self.refuse('part.unknown', f'{d.name} has no function {e.name} of its own', e)
            if e.name in d.members: self.reach(d, e.name, e)
            b = m.block; e.parts['member'] = m
            by = {n: Var() for n, _ in b.of}; self.inner += [(v, e) for v in by.values()]; t = self.fresh(m.type, m.of, m.node.of, b.home, e, by) if m.of else replace(m.type, by); b.home.wish(self, b, by, e)
            self.uses(b.home, m.node, b, {**by, **(dict(zip(m.of, e.made)) if m.of else {})}, e); return t, []
        p = self.step(self.place(e.of), e)
        if moves(p.type):
            if p.root is None and p.through == '': return p.type, p.lent
            self.stays(p, e)
        return p.type, list(p.lent) if keeps(p.type) else []
    def module(self, e): return self.file.uses.get(e.name) if e.kind == 'name' and not self.find(e.name) else None
    def bits(self, e): return e.of.kind == 'name' and e.of.name == 'bits' and not self.find('bits')
    def type_named(self, e):
        d = None
        if e.kind == 'kind': d = self.file.kind(e.name)
        elif e.kind == 'part' and e.name[0].isupper() and (f := self.module(e.of)): d = f.kinds.get(e.name)
        if not d: return None
        if d.home: d.home.fill(d)
        return d.members['='].decl if d.shape == 'alias' else d

    def _kind(self, e, want): return self.alternative(self.file.owner(e.name), e.name, e)
    def alternative(self, d, name, at, items=None):
        if not d: self.refuse('name.unknown', f'{name} is not an alternative of any type here', at)
        if d is SYSTEM: self.reach(d, '_start', at)
        d.home.fill(d)
        name = name if name in d.kinds else d.name  # a second name of a record makes that record
        k = d.kinds[name]; at.parts.update(decl=d, real=name); vars = tuple(Var() for _ in d.of); self.inner += [(v, at) for v in vars]; t = Named(d, vars); by = {n: v for (n, _), v in zip(d.of, vars)}
        if k is None:
            if items is not None: self.refuse('call.count', f'{name} holds nothing', at)
            return t, []
        if items is None: self.refuse('call.count', f'{name} needs its parts', at)
        return t, by, k
    def build(self, d, name, e, want):
        got = self.alternative(d, name, e, e.items)
        for n in got[2][0]: self.reach(d, n, e)
        t, by, (names, types) = got; e.parts['names'] = names
        second = (self.module(e.of.of) if e.of.kind == 'part' else self.file).kind(name)
        if second and second.shape == 'alias' and second.members['='].args: self.agree(t, second.members['='], e)
        if isinstance(want, Named) and want.decl is d: self.same(t, want) if not holds(want, lambda x: isinstance(x, Any)) else [self.same(a, b) for a, b in zip(t.args, want.args)]
        lent = self.arguments(names, [replace(x, by) for x in types], e.items, e); d.home.wish(self, d, by, e); self.settle()
        return t, lent

    def _shared(self, e):
        if len(e.items) != 1: self.refuse('call.count', 'Shared takes one value', e)
        t, lent = self.use(e.items[0][1]); return Named(SHARED, (t,)), lent

    def arguments(self, names, types, items, e, held=()):
        """Checks what is passed and gives the loans that come along. `held` is what was worked out before."""
        if len(items) != len(types):
            for n, x in items:
                if n and n not in names: self.refuse('call.name', f'there is no {n} here', x)
            self.refuse('call.count', f'{len(types)} values are needed, not {len(items)}', e)
        seen, loans, named = set(), [], []; self.push(); self.hidden(self.quiet(held))
        for i, (n, x) in enumerate(items):
            if n:
                if n not in names: self.refuse('call.name', f'there is no {n} here', x)
                i = names.index(n)
            if i in seen: self.refuse('group.twice', f'{names[i]} is given twice', x)
            seen.add(i); t, lent = self.use(x, types[i])
            loans = self.waits(loans, lent, x)
            if lent and (l := self.says_which(x)): named.append(l)
        self.pop()
        # Such a name is looked at when the call starts, with what the later arguments made it hold.
        return loans + [y for l in named for y in l.lent if y not in loans]

    def _call(self, e, want):
        f = e.of
        if f.kind == 'kind':
            if f.name == 'Shared': return self._shared(e)
            return self.build(self.file.owner(f.name), f.name, e, want)
        if f.kind == 'part':
            m = self.module(f.of)
            if m and f.name.lstrip('_')[:1].isupper():
                if f.name.startswith('_'): self.refuse('name.private', f'{f.name} is private to its file', f)
                return self.build(m.alternatives.get(f.name) or (m.owner(f.name) if f.name in m.kinds else None), f.name, e, want)
            if not m and not self.bits(f) and not self.type_named(f.of): return self.dot(e, f, want)
        t, lent = self.use(f) if not self.is_place(f) else (self.look(f), list(self.place(f).lent)); t = plain(t)
        if not isinstance(t, Fun): self.refuse('type.unclear' if isinstance(t, Var) else 'call.function', f'{show(t)} is not a function', e)
        names = self.names_of(f)
        if want is not None and not isinstance(want, Var) and not isinstance(plain(t.gives), (Never, Ref, Any)) and not holds(want, lambda x: isinstance(x, Any)): self.same(t.gives, want) if alike(t.gives, want) else None
        given = self.arguments(names or ('',) * len(t.params), t.params, e.items, e, () if self.is_place(f) else lent); self.settle()
        return t.gives, self.called(t.params if self.names_of(f) and not (f.kind == 'name' and self.find(f.name)) else (t,), t.gives, lent + given)

    def names_of(self, f):
        n = None
        if f.kind == 'name' and (l := self.find(f.name)): return l.params
        if f.kind == 'name' and f.name in PROVIDED: return PROVIDED[f.name][0]
        if f.kind == 'name': n = self.file.values.get(f.name)
        elif f.kind == 'part' and (m := self.module(f.of)): n = m.values.get(f.name)
        elif f.kind == 'part' and (d := self.type_named(f.of)): return (d.members.get(f.name) or self.added(d, f.name, f)).names
        return tuple(p.name for p in n.value.params) if n and n.value.kind == 'function' else None

    def dot(self, e, f, want):
        p = self.place(f.of); t = plain(p.type)
        if f.name == 'copy' and not e.items:
            self.access(p, 'read', f); return bare(t), self.inside(self.follow(p), p.lent) if keeps(bare(t)) else []
        q = self.follow(p); t = plain(q.type); part = self.part_type(t, f.name)
        if part:
            if isinstance(t, Named): self.reach(t.decl, f.name, f)
            if not isinstance(plain(part), Fun): self.refuse('call.function', f'{f.name} is not a function', e)
            self.access(q, 'read', f); lent = self.arguments(('',) * len(part.params), part.params, e.items, e, p.given); self.settle()
            return part.gives, self.called((part,), part.gives, lent + list(p.lent))
        m = self.member(t, f.name, f, called=True)
        if not m or m.how is None:
            if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', f)
            self.refuse('part.unknown', f'{show(t)} has no {f.name}', f)
        sig = self.fresh(m.whole if m.of else m.type, m.of, m.node.of if m.of else [], m.block.home if m.of else None, e, {n: a for (n, _), a in zip(m.block.of, t.args)} if m.of else {})
        f.parts['member'] = m if isinstance(m.block, Block) else None
        if m.of: self.uses(m.block.home, m.node, m.block, {**{n: a for (n, _), a in zip(m.block.of, t.args)}, **dict(zip(m.of, e.made))}, f)
        lent = self.arguments(m.names if any(m.names) else ('',) * len(sig.params), sig.params, e.items, e, p.given); self.settle()
        if m.how == '':
            self.taken(f.of, p, f)
            if self.is_place(f.of):
                for old in lent: self.clash(old, q.root, q.path, 'move' if moves(t) else 'read', f)
            return sig.gives, self.called((t, *sig.params), sig.gives, lent + list(p.lent))
        if m.how == '&var' and q.root is None: self.refuse('grammar.place', 'only a name, or a part of one, can be changed', f)
        mine = self.lend(q, m.how == '&var', f)
        if f.name == 'push!' and isinstance(t, Named) and t.decl is LIST and (refers(t) or holds(t, lambda x: isinstance(x, Var))):
            # The one function that puts an item behind a `&var`. On a name of this function it is `xs := xs.pushed(item)`.
            if q.through: self.owned(t, f)
            else: self.keep_in(q.root, lent, f)
        for old in lent:
            for new in mine: self.clash(old, new.root, new.path, '&var' if new.var else '&', f)
        return sig.gives, self.called((t, *sig.params), sig.gives, lent + mine)

    def taken(self, e, p, at):
        """A function that takes `self` takes the value like any other, whether a dot or an operator calls it."""
        q = self.follow(p)
        if not moves(q.type): return self.access(q, 'read', at)
        if q.through: self.stays(q, at)
        if self.is_place(e): self.use(e)

    def _pass(self, e, _):
        got, lent = self.use(e.of); t = bare(got); gives = plain(self.gives) if self.gives is not None else None
        name = t.decl.name if isinstance(t, Named) and t.decl.home is self.file.core else ''
        if name not in ('Option', 'Result'): self.refuse('pass.type', f'? needs an Option or a Result, this is {show(t)}', e)
        if isinstance(plain(got), Ref) and moves(t): self.refuse('move.part', 'this is only lent, so ? cannot take it apart; copy it first', e)
        if not isinstance(gives, Named) or gives.decl is not t.decl: self.refuse('pass.type', f'this function does not give {show(t)}', e)
        if name == 'Result':
            if not self.same(t.args[1], gives.args[1]): self.refuse('pass.type', f'? would pass on {show(t.args[1])}, and the function fails with {show(gives.args[1])}', e)
            self.leaves(self.given(t.args[1], lent), self.floor + 1, e)
        return t.args[0], lent
