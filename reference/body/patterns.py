"""Patterns bind names to what they look inside, and choices are made of them."""
from kinds import *
from .places import Place


class Patterns:
    # Looking inside.
    def looks(self, value, patterns, lends=None):
        """Binds the names of patterns that look inside a value; gives the type looked at."""
        var = value.kind == 'lend' and value.var; stays = self.is_place(value) or value.kind == 'lend'
        if value.kind == 'lend': p = self.follow(self.place(value.of)); lent = self.lend(p, value.var, value); p.type = plain(p.type); on = False
        elif stays:
            p = self.follow(self.place(value)); self.access(p, 'read', value); on = not p.reads and changing(p.type)
            lent = self.lent_on(p, value) if on else self.lend(p, False, value)
        else:
            t, lent = self.use(value); p = Place(bare(t), None); stays = isinstance(plain(t), Ref); on = stays and plain(t).var
        if lends is not None: lends[:] = lent
        for x in patterns: self.bind(x, p.type, 'var' if var else 'on' if on else 'ref' if stays else '', lent)
        return plain(p.type)
    def bind(self, p, t, how, lent, top=True):
        t = plain(t); k = p.kind
        if k == 'any': return
        if k == 'bind':
            if how == 'var': t = t if isinstance(t, Ref) else Ref(True, t)
            elif how and isinstance(t, Ref): t = t if how == 'on' else Ref(False, t.of)
            elif how and moves(t): t = Ref(False, t)
            self.name(p.name, t, p.at, lent=lent if keeps(t) else ()); return
        while isinstance(t, Ref): how = (how or 'on') if t.var and how != 'ref' else 'ref'; t = plain(t.of)
        if k == 'literal':
            if p.type == 'Int' and t == Byte:
                if not 0 <= p.value < 256: self.refuse('text.number_size', 'a Byte goes from 0 to 255', p)
            else: self.agree({'Int': Int, 'Byte': Byte, 'Text': Text}[p.type], t, p)
            return
        if k == 'ways':
            found = []
            for w in p.ways: self.push(); self.bind(w, t, how, lent); found.append(self.scopes.pop())
            for f in found[1:]:
                if f.keys() != found[0].keys(): self.refuse('pattern.names', 'joined patterns bind the same names', p)
                for n in f: self.agree(f[n].type, found[0][n].type, p)
            for n, l in found[0].items(): self.name(n, l.type, p.at, lent=l.lent)
            return
        if k == 'group':
            if isinstance(t, Var): self.agree(Group((), tuple(Var() for _ in p.items)), t, p); t = plain(t)
            if not isinstance(t, Group): self.refuse('type.mismatch', f'{show(t)} is not a group', p)
            names, types = t.names, t.types
        else:
            d = self.shape_owner(p); made = Named(d, tuple(Var() for _ in d.of)); self.agree(made, t, p); inner = d.kinds[p.real]
            if inner is None:
                if p.items is not None: self.refuse('pattern.count', f'{p.path[-1]} holds nothing', p)
                return
            if p.items is None: self.refuse('pattern.count', f'{p.path[-1]} holds {len(inner[1])} parts', p)
            by = {n: a for (n, _), a in zip(d.of, made.args)}; names, types = inner[0], [replace(x, by) for x in inner[1]]
        if len(p.items) != len(types): self.refuse('pattern.count', f'{len(types)} parts are needed', p)
        order = []
        for i, (n, x) in enumerate(p.items):
            if n and n not in names: self.refuse('part.unknown', f'there is no part {n}', x)
            i = names.index(n) if n else i
            if i in order: self.refuse('group.twice', 'a part is given twice', x)
            order.append(i); self.bind(x, types[i], how, lent)
        p.parts['order'] = order
    def shape_owner(self, p):
        f = self.file
        for step in p.path[:-1]:
            if step not in f.uses: self.refuse('name.unknown', f'{step} is not a module here', p)
            f = f.uses[step]
        name = p.path[-1]
        if f is not self.file and name.startswith('_'): self.refuse('name.private', f'{name} is private to its file', p)
        d = f.owner(name) if f is self.file or name in f.kinds or name in f.alternatives else None
        if not d: self.refuse('name.unknown', f'{name} is not an alternative of any type here', p)
        p.parts['real'] = name if name in d.kinds else d.name; return d

    def _choose(self, e, want):
        out = want if want is not None else Var(); before = dict(self.moved); after = {}; lent = []; rows = []; alive = False; t = None; given = []
        # The value is looked at once; each choice binds its own names.
        first = True
        for c in e.choices:
            self.push(); saved = dict(self.moved)
            if first: t = self.looks(e.value, [c.pattern], given); first = False
            else: self.moved = dict(before); t = self.looks(e.value, [c.pattern], given)
            if self.covers(rows, c.pattern, t): self.refuse('choose.never', 'the choices above already cover this', c)
            if c.test: self.choice_test(c.test, given); before.update({l: at for l, at in self.moved.items() if l not in self.scopes[-1].values()})
            else: rows.append(self.row(c.pattern))
            if c.value.kind == 'change': self.line(c.value); got, l = UNIT, []; self.agree(UNIT, out, c)
            else: got, l = self.use(c.value, out)
            self.leaves(l, len(self.scopes), c); self.pop()
            if not isinstance(plain(got), Never) and not self.never(c.value): alive = True; after.update(self.moved)
            lent += l
        if not e.choices: self.refuse('choose.missing', 'no case is covered', e)
        gone = self.missing([[r] for r in rows], [t])
        if gone is not None: self.refuse('choose.missing', f'{gone[0]} is not covered', e)
        self.moved = after if alive else before
        return (out if alive else NEVER), lent
    def choice_test(self, test, lent):
        """The test of a choice. When it fails the choices below look at the same value, so that stays as it is."""
        names = [l for l in self.scopes[-1].values() if l.name]; self.hidden(lent); held = list(self.scopes[-1].values())[-1]
        self.test(test); held.lent = []
        for l in names:
            if l in self.moved: self.refuse('move.part', f'{l.name} is still needed when this test fails; copy it or use a reference', self.moved[l])
    def never(self, e): return e.kind in ('return', 'break', 'continue')
