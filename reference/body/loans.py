"""Which names keep which values lent, and what that forbids."""
from dataclasses import dataclass, field
from kinds import Byte, Int, SHARED, Named, bare, keeps, plain, single


# Names and what they lend.
@dataclass(eq=False)
class Local:
    name: str
    type: object
    var: bool
    depth: int
    lent: list = field(default_factory=list)    # loans this name keeps alive
    outside: bool = False   # what a parameter can change, which has no name in the function
    params: tuple = None    # the parameter names, when it is a function written here
@dataclass(frozen=True)
class Loan: root: object; path: tuple; var: bool; through: bool = False


class Lending:
    # Lending.
    def access(self, p, how, at, but=None):
        """how: read, change, move, & or &var."""
        if p.root is None: return
        if p.root in self.moved: self.refuse('move.used', f'{p.root.name} has moved away', at)
        for s in self.scopes:
            for l in s.values():
                if l is but: continue
                for x in l.lent: self.clash(x, p.root, p.path, how, at)
    def clash(self, x, root, path, how, at):
        if x.root is root and not root.outside and all(a == b for a, b in zip(x.path, path)) and (x.var or how not in ('read', '&')):
            self.refuse('loan.busy', f'{root.name or "this value"} is lent and cannot be used like this', at)
    def leaves(self, lent, depth, at):
        """A value with these loans goes to a place that lives as long as scope `depth - 1`."""
        for x in lent:
            if not x.through and x.root.depth >= depth: self.refuse('loan.outlives', f'this points at {x.root.name or "a value"} that is gone by then', at)
    def lend(self, p, var, at):
        self.access(p, '&var' if var else '&', at)
        if var and not p.can: self.refuse('change.fixed', f'{p.root.name if p.root else "this"} cannot be changed', at)
        return self.lent_out(p, var)
    def lent_on(self, p, at):
        """The `&var` inside a value that stays where it is: whoever gets it has it alone."""
        self.access(p, '&var', at); return self.lent_out(p, True)
    def lent_out(self, p, var):
        # Behind a `&` nothing can be changed, also not through a `&var` that is found there.
        more = list(p.lent) if var else self.quiet(p.lent)
        return more if p.through == '&' else [Loan(p.root or Local('', p.type, False, 1 << 30, list(p.lent)), p.path, var, p.through == '&var'), *more]
    def quiet(self, lent): return [Loan(x.root, x.path, False, x.through) for x in lent]
    def outside(self, type):
        """What a parameter can change stands outside the function, and is there longer than anything in it."""
        return [Loan(Local('', type, False, len(self.scopes) - 1, outside=True), (), True, True)] if single(type) else []

    def hold(self, e):
        """What an expression has already looked at stays lent until all of it is worked out."""
        if not self.is_place(e): return
        p = self.placed.get(id(e)) or self.follow(self.place(e))
        if p.root and plain(p.type) not in (Int, Byte): self.hidden([Loan(p.root, p.path, False, True)])

    def says_which(self, e):
        """Whether this only says which name is meant, `x`, `&x` or `&var x`. That name stays where it is, whatever it holds.
        A reference that a function gave may point at an item, and what is in a `Shared` goes away with it."""
        e = e.of if e.kind == 'lend' else e; l = self.find(e.name) if e.kind == 'name' else None
        if not l: return False
        t = bare(l.type); return not (isinstance(t, Named) and t.decl is SHARED)
    def waits(self, before, lent, at):
        """A value of several, like an argument, waits for the ones after it, and nothing uses its references yet."""
        for old in before:
            for new in lent: self.clash(old, new.root, new.path, '&var' if new.var else '&', at)
        for x in before:
            if x.root in self.moved: self.refuse('move.used', f'{x.root.name} has moved away', at)
        if not self.says_which(at): self.hidden(self.quiet(lent))
        return before + lent

    def keep(self, p, lent, at):
        """These loans now live in this place, and in whatever a `&var` in it leads to."""
        if p.root and lent: self.keep_in(p.root, lent, at)
        if p.through: self.spread(p.lent, lent, at)
    def spread(self, into, lent, at):
        """Every name that these loans can change may now hold the others."""
        for x in into:
            if x.var and x.root.depth < 1 << 30 and keeps(bare(x.root.type)): self.keep_in(x.root, [l for l in lent if l.root is not x.root], at)
    def mix(self, a, b, at):
        """Two things that a function is given: each may end up in what the other can change."""
        self.spread(a, b, at); self.spread(b, a, at)
    def stir(self, t, lent, at):
        """One thing that a function is given. With a `&var` inside, what else is in it may end up behind that."""
        if len(lent) > 1 and single(bare(t)): self.spread(lent, lent, at)
    def inside(self, p, lent):
        """What a value can hold that is taken out from behind a reference: whatever the names hold that the reference leads to, but not the reference."""
        return [y for x in lent for y in x.root.lent] if p.through else list(lent)
    def keep_in(self, root, lent, at):
        self.leaves(lent, root.depth + 1, at)
        root.lent = root.lent + [l for n, l in enumerate(lent) if l.root.depth < 1 << 30 and l not in root.lent and l not in lent[:n]]
    def held(self, depth):
        """How many loans the names around here hold, up to this depth of scopes."""
        return sum(len(l.lent) for s in self.scopes[:depth] for l in s.values())
