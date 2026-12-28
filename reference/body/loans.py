"""Which names keep which values lent, and what that forbids."""
from dataclasses import dataclass, field
from kinds import Byte, Int, SHARED, Named, bare, plain


# Names and what they lend.
@dataclass(eq=False)
class Local:
    name: str
    type: object
    var: bool
    depth: int
    lent: list = field(default_factory=list)    # loans this name keeps alive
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
        if x.root is root and all(a == b for a, b in zip(x.path, path)) and (x.var or how not in ('read', '&')):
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
        if p.through == '&': return list(p.lent)
        return [Loan(p.root or Local('', p.type, False, 1 << 30), p.path, var, p.through == '&var'), *p.lent]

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
        if not self.says_which(at): self.hidden([Loan(x.root, x.path, False, x.through) for x in lent])
        return before + lent

    def keep(self, p, lent, at):
        """These loans now live in this place."""
        if p.root and lent: self.leaves(lent, p.root.depth + 1, at); p.root.lent = p.root.lent + [l for l in lent if l not in p.root.lent]
