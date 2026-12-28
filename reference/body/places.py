"""Where a value stands: names, their parts and items."""
from dataclasses import dataclass, field
from kinds import *
from .loans import Local, Loan


@dataclass
class Place:
    type: object
    root: object
    path: tuple = ()
    can: bool = False       # may be changed
    through: str = ''       # '', '&' or '&var': the last kind of reference followed
    given: list = field(default_factory=list)   # what a value without a name keeps lent
    @property
    def lent(self): return self.root.lent if self.root else self.given


class Places:
    # Places.
    def kept(self, e):
        """The place of a value that a file defines. It can be read and lent, and never moves."""
        if e.kind == 'name' and not self.find(e.name): f, name = self.file, e.name
        elif e.kind == 'part' and (f := self.module(e.of)) and not e.name.startswith('_'): name = e.name
        else: return None
        if name not in f.values or f.values[name].value.kind == 'function': return None
        t, _ = f.value(name, e.at); return Place(t, f.owners.setdefault(name, Local(name, t, False, 0)), ('',))
    def is_place(self, e): return self.kept(e) is not None or e.kind == 'name' and self.find(e.name) is not None or e.kind in ('part', 'index') and self.is_place(e.of) and not isinstance(plain(self.place(e.of).type), Mod)
    def place(self, e):
        if e.kind == 'name' and (l := self.find(e.name)): return Place(l.type, l, (), l.var)
        if (p := self.kept(e)): return p
        # What stands in a module is not a part of it: an alternative named that way is a value like any other.
        if e.kind == 'index' or e.kind == 'part' and not self.module(e.of): return self.step(self.place(e.of), e)
        t, lent = self.use(e); return Place(t, None, (), False, '', lent)
    def through(self, p): t = plain(p.type); return Place(t.of, p.root, p.path, t.var and p.through != '&', '&' if p.through == '&' or not t.var else '&var', p.given)
    def follow(self, p):
        """Through references."""
        while isinstance(plain(p.type), Ref): p = self.through(p)
        return p
    def step(self, p, e):
        p = self.follow(p); t = plain(p.type)
        if e.kind == 'index':
            self.push(); self.hidden([Loan(p.root, p.path, False, True)] if p.root else self.quiet(p.lent)); self.use(e.which, Int); self.pop()
            if t == Text: return Place(Byte, None)
            if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', e)
            if not isinstance(t, Named) or t.decl is not LIST: self.refuse('type.mismatch', f'{show(t)} has no items', e)
            return Place(t.args[0], p.root, p.path + ('[]',), p.can, p.through, p.given)
        got = self.part_type(t, e.name)
        if not got: self.refuse('type.unclear' if isinstance(t, Var) else 'part.unknown', f'{show(t)} has no part {e.name}', e)
        if isinstance(t, Named): self.reach(t.decl, e.name, e)
        return Place(got, p.root, p.path + (e.name,), p.can, p.through, p.given)
    def part_type(self, t, name):
        t = plain(t)
        if t == Named(SYSTEM): return {'out': Named(OUTPUT), 'error': Named(OUTPUT), 'input': Named(INPUT), 'files': Named(FILES), '_start': Int}.get(name)
        if t in (Named(OUTPUT), Named(INPUT)): return {'_file': Int}.get(name)
        if t == Named(FILES): return {'_from': Int}.get(name)
        if isinstance(t, Group): return dict(zip(t.names, t.types)).get(name)
        if isinstance(t, Named) and t.decl.home:
            t.decl.home.fill(t.decl)
            if t.decl.shape == 'record': names, types = t.decl.kinds[t.decl.name]; by = {n: a for (n, _), a in zip(t.decl.of, t.args)}; return replace(dict(zip(names, types))[name], by) if name in names else None
