"""Operators, and the functions that stand behind them."""
from kinds import *
from .built import OPERATORS
from .loans import Loan
from .places import Place


class Operators:
    def _negate(self, e, want):
        got, lent = self.peek(e.a); t = bare(got)
        if t == Int: self.look(e.a, Int) if self.is_place(e.a) else None; return Int, []
        return self.operator(got, 'negate', e.a, lent, [], e)
    def peek(self, e, hope=None):
        """The type of an operand, before it is known how it is used. A place is looked at later, anything else now."""
        return (self.follow(self.place(e)).type, []) if self.is_place(e) else self.use(e, hope)
    def looked(self, e, want=None):
        """Like `look`, with what the one who looks is lent."""
        if self.is_place(e): t = self.look(e, want); return t, self.lend(self.follow(self.place(e)), False, e)
        return self.lent_value(*self.use(e, want))
    def lent_value(self, t, lent): return bare(t), lent if isinstance(plain(t), Ref) else self.lent_out(Place(t, None, (), False, '', lent), False)
    def operator(self, t, name, a, mine, others, e):
        """An operator on a type with the function for it: a call with the first operand as self."""
        got = t; t = bare(t); a.parts.setdefault('seen', got)
        if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', e)
        m = self.member(t, name, e)
        if not m or len(m.type.params) != len(others): self.refuse('type.mismatch', f'{show(t)} has no {name}' + ('; texts are joined inside quotes: "{a}{b}"' if t == Text and name == 'add' else ''), e)
        kept = []
        if self.is_place(a):
            if m.how == '': p = self.place(a); mine = list(p.lent); self.taken(a, p, a); kept = [Loan(p.root, p.path, False, True)]
            else: mine = self.looked(a)[1]
        elif m.how == '&': mine = self.lent_value(got, mine)[1]
        else: self.taken(a, Place(got, None), a)
        self.push(); self.hidden(self.quiet(mine) + kept); lent = []
        for x in others:
            want = plain(m.type.params[0])
            _, lent = self.looked(x, want.of) if isinstance(want, Ref) and not want.var else self.use(x, want)
        self.pop()
        for old in mine:
            for new in lent: self.clash(old, new.root, new.path, '&var' if new.var else '&', e)
        self.settle()
        return m.type.gives, self.called((t, *m.type.params), m.type.gives, mine + lent)
    def _operator(self, e, want):
        a, b, op = e.a, e.b, e.op; number = lambda x: x.kind == 'number'
        hope = want if op in OPERATORS and want in (Int, Byte) else None
        if op in ('==', '!='):
            if number(a) and not number(b): t = self.look(b); self.look(a, t)
            else:
                t, mine = self.looked(a); deep = holds(t, lambda x: isinstance(x, Ref)); self.push(); self.hidden(self.quiet(mine) if t not in (Int, Byte) else []); u = self.look(b, None if deep else t); self.pop()
                if not self.same(unref(t), unref(u)): self.agree(u, t, b)
            if isinstance(plain(t), Var): self.refuse('type.unclear', 'say what type this is', e)
            if holds(t, lambda x: isinstance(x, (Fun, Any, Rigid)) or x in (Named(OUTPUT), Named(INPUT), Named(FILES))): self.refuse('type.equal', f'{show(t)} cannot be compared', e)
            return self.bool(), []
        if number(a) and not number(b): got = t = self.look(b); self.look(a, t if t in (Int, Byte) else None); first = None; lent = []
        else: got, lent = self.peek(a, hope); t = bare(got); first = a
        if t in (Int, Byte) or t == Text and op not in OPERATORS:
            if first is not None:
                if self.is_place(a): lent = self.looked(a)[1]
                self.push(); self.hidden(self.quiet(lent) if t == Text else []); self.look(b, t); self.pop()
            return (t if op in OPERATORS else self.bool()), []
        if op in OPERATORS: return self.operator(got, OPERATORS[op], a, lent, [b], e)
        self.operator(got, 'less', a, lent, [b], e); return self.bool(), []
    def _index(self, e, _):
        p = self.step(self.place(e.of), e)
        if moves(p.type): self.stays(p, e)
        return p.type, list(p.lent) if keeps(p.type) else []
