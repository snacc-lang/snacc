"""Expressions: what each is, and whether it is copied, moved or lent."""
from kinds import *
from parse.tree import Node
from .loans import Local, Loan
from .places import Place


class Values:
    # Values. `use` takes the value: it copies or moves. `look` only reads it.
    def use(self, e, want=None):
        want = plain(want) if want is not None else None
        if self.is_place(e):
            p = self.place(e); t = plain(p.type)
            if isinstance(t, Ref) and isinstance(want, Ref) or isinstance(t, Ref) and (want is None or isinstance(want, Var)):
                if t.var and isinstance(want, Ref) and not want.var: t = Ref(False, t.of)
                q = self.follow(p); lent = self.lend(q, t.var, e)
                if want is not None: t = self.agree(t, want, e)
                return t, lent
            if isinstance(t, Ref): p = self.follow(p); t = plain(p.type); e.parts['read'] = True
            if want is not None:
                got = self.agree(t, want, e)
                if isinstance(plain(got), Any) and not isinstance(t, Any): self.owned(t, p.lent, e)
            else: got = t
            if moves(t):
                if p.through or p.path: self.refuse('move.part', 'a value cannot move out of here; copy it or use a reference', e)
                self.access(p, 'move', e); self.moved[p.root] = e.at
            else: self.access(p, 'read', e)
            return got, list(p.lent) if keeps(t) else []
        t, lent = getattr(self, '_' + e.kind)(e, want); return self.agreed(e, plain(t), lent, want)
    def agreed(self, e, t, lent, want):
        if want is not None:
            if isinstance(t, Ref) and not isinstance(want, (Ref, Var)) and not moves(t.of): t = plain(t.of); e.parts['read'] = True
            got, t = t, self.agree(t, want, e)
            if isinstance(t, Any) and not isinstance(got, Any): self.owned(got, lent, e)
        return t, lent
    def look(self, e, want=None):
        if self.is_place(e): p = self.placed[id(e)] = self.follow(self.place(e)); self.access(p, 'read', e); t = p.type
        else: t, _ = self.use(e, want); t = bare(t)
        return self.agree(t, want, e) if want is not None else plain(t)
    def test(self, e):
        """A condition. Its names land in the current scope."""
        if e.kind == 'and': self.test(e.a); self.test(e.b)
        elif e.kind == 'fits': self.looks(e.value, [e.pattern])
        else: self.look(e, self.bool())
    def closed(self, e): self.push(); self.test(e); self.pop(); return self.bool(), []
    _not = lambda self, e, _: self.closed(e.a)
    _parens = lambda self, e, _: self.closed(e.of)
    _and = _fits = lambda self, e, _: self.closed(e)
    def _or(self, e, _): self.closed(e.a); before = dict(self.moved); self.closed(e.b); self.moved.update(before); return self.bool(), []

    def _number(self, e, want):
        if want == Byte:
            if not 0 <= e.value < 256: self.refuse('text.number_size', 'a Byte goes from 0 to 255', e)
            e.parts['byte'] = True; return Byte, []
        return Int, []
    def _character(self, e, _): return Byte, []
    def _text(self, e, _):
        for p in e.value:
            if isinstance(p, bytes): continue
            t, _ = self.block(p, None); t = bare(t)
            if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', p)
            m = self.member(t, 'text')
            if not m or m.how != '&' or m.type.params or not self.same(m.type.gives, Text): self.refuse('type.interface', f'{show(t)} has no text()', p)
        return Text, []
    def _any(self, e, _): self.refuse('grammar.value', '_ is not a value', e)
    def _block(self, e, want): return self.block(e, want)
    def _return(self, e, _):
        if self.gives is None: self.refuse('grammar.value', 'there is no function to return from', e)
        if e.value: _, lent = self.use(e.value, self.gives); self.leaves(lent, self.floor + 1, e)
        else: self.agree(UNIT, self.gives, e)
        return NEVER, []
    def _break(self, e, _):
        if not self.loops: self.refuse('loop.outside', 'there is no loop here', e)
        self.loops[-1]['breaks'].append(dict(self.moved)); return NEVER, []
    def _continue(self, e, _):
        if not self.loops: self.refuse('loop.outside', 'there is no loop here', e)
        self.round(self.loops[-1]); return NEVER, []

    def _name(self, e, want):
        f = self.file
        if e.name == 'stop': return Fun((Text,), NEVER), []
        if e.name in f.uses: return Mod(f.uses[e.name]), []
        if e.name not in f.values: self.refuse('name.unknown', f'{e.name} is not defined', e)
        t, of = f.value(e.name, e.at); return self.fresh(t, of, f.values[e.name].of, f, e), []

    def _function(self, e, want):
        t = self.file.signature(e, self.of, self.me); saved = self.gives, self.loops, self.floor, dict(self.moved)
        names = [s for s in self.scopes]; self.gives, self.loops, self.floor = t.gives, [], len(self.scopes); self.frame = names
        used = self.captured(e, set())
        lent = []
        for l in used: p = Place(l.type, l, (), False, '', l.lent); q = self.follow(p); lent += self.lend(q, False, e)
        # Inside, the names around are only read.
        hid = [(l, l.var, l.type) for l in used]
        for l in used:
            l.var = False
            if isinstance(plain(l.type), Ref) and plain(l.type).var: l.type = Ref(False, plain(l.type).of)
        before = set(self.moved); self.function(e, t, e.at)
        for l, at in self.moved.items():
            if l not in before: self.refuse('move.part', f'{l.name} belongs to the function around; copy it', at)
        for l, v, x in hid: l.var, l.type = v, x
        self.gives, self.loops, self.floor, self.moved = saved
        return t, lent
    def captured(self, n, out):
        if isinstance(n, Node):
            if n.kind == 'name' and (l := self.find(n.name)) and l not in out: out.add(l)
            for v in n.parts.values(): self.captured(v, out)
        elif isinstance(n, (list, tuple)):
            for v in n: self.captured(v, out)
        return out

    def _list(self, e, want):
        item = want.args[0] if isinstance(want, Named) and want.decl is LIST else Var(); lent = []
        self.push()
        for x in e.items: lent = self.waits(lent, self.use(x, item)[1], x)
        self.pop()
        return Named(LIST, (item,)), lent
    def _group(self, e, want):
        wants = want.types if isinstance(want, Group) and len(want.types) == len(e.items) else [None] * len(e.items)
        got = []; lent = []; self.push()
        for (_, x), w in zip(e.items, wants): got.append(self.use(x, w)); lent = self.waits(lent, got[-1][1], x)
        self.pop(); names = tuple(n for n, _ in e.items if n)
        return Group(names, tuple(t for t, _ in got)), lent
    def _range(self, e, _): self.refuse('type.mismatch', 'a range stands only after in', e)
    def _lend(self, e, want):
        if not self.is_place(e.of) and not e.var:
            wish = plain(want.of) if isinstance(want, Ref) else None
            t, lent = getattr(self, '_' + e.of.kind)(e.of, wish); t = plain(t)
            # A Shared reads as what it holds, unless it is asked for itself.
            if shared(t) and wish is not None and not shared(wish) and not isinstance(wish, Var): inside = self.follow(Place(t, None, (), False, '', lent)).type; return Ref(False, inside), [Loan(Local('', t, False, 1 << 30, list(lent)), (), False), *lent]
            t, lent = self.agreed(e.of, t, lent, wish)
            if not isinstance(plain(t), Ref): return Ref(False, t), [Loan(Local('', t, False, 1 << 30, list(lent)), (), False), *lent]
        p = self.place(e.of)
        # What is in a `Shared` only reads, but a name that holds one can be given another.
        whole = isinstance(want, Ref) and shared(want.of)
        while isinstance(plain(p.type), Ref): p = self.through(p)
        if not e.var and not whole: p = self.follow(p)
        if p.root is None and e.var: self.refuse('grammar.place', 'only a name, or a part of one, can be changed or lent', e)
        return Ref(e.var, p.type), self.lend(p, e.var, e)
