"""Operators, and the functions that stand behind them."""
from kinds import *
from .built import OPERATORS


class Operators:
    def _negate(self, e, want):
        t = self.look(e.a) if not self.is_place(e.a) else plain(self.follow(self.place(e.a)).type)
        if t == Int: self.look(e.a, Int) if self.is_place(e.a) else None; return Int, []
        return self.operator(t, 'negate', [], e)
    def operator(self, t, name, others, e):
        """An operator on a type with the function for it."""
        if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', e)
        m = self.member(t, name)
        if not m or len(m.type.params) != len(others): self.refuse('type.mismatch', f'{show(t)} has no {name}', e)
        for x in others: self.use(x, m.type.params[0]) if not isinstance(plain(m.type.params[0]), Ref) else self.look(x, plain(m.type.params[0]).of)
        return m.type.gives, []
    def _operator(self, e, want):
        a, b, op = e.a, e.b, e.op; number = lambda x: x.kind == 'number'
        hope = want if op in OPERATORS and want in (Int, Byte) else None
        if op in ('==', '!='):
            if number(a) and not number(b): t = self.look(b); self.look(a, t)
            else:
                t = self.look(a); deep = holds(t, lambda x: isinstance(x, Ref)); self.push(); self.hold(a); u = self.look(b, None if deep else t); self.pop()
                if not self.same(unref(t), unref(u)): self.agree(u, t, b)
            if isinstance(plain(t), Var): self.refuse('type.unclear', 'say what type this is', e)
            if holds(t, lambda x: isinstance(x, (Fun, Any, Rigid)) or x in (Named(OUTPUT), Named(INPUT))): self.refuse('type.equal', f'{show(t)} cannot be compared', e)
            return self.bool(), []
        if number(a) and not number(b): t = self.look(b); self.look(a, t if t in (Int, Byte) else None); first = None
        else: t = self.look(a, hope) if not self.is_place(a) else plain(self.follow(self.place(a)).type); first = a
        if t in (Int, Byte) or t == Text and op not in OPERATORS:
            if first is not None and self.is_place(a): self.look(a)
            if first is not None: self.push(); self.hold(a); self.look(b, t); self.pop()
            return (t if op in OPERATORS else self.bool()), []
        if op in OPERATORS:
            m = self.member(t, OPERATORS[op])
            self.push()
            if m and m.how == '' and moves(t) and self.is_place(a): self.use(a)
            elif self.is_place(a): self.look(a)
            self.hold(a)
            got = self.operator(t, OPERATORS[op], [b], e); self.pop(); return got
        self.push()
        if self.is_place(a): self.look(a); self.hold(a)
        self.operator(t, 'less', [b], e); self.pop(); return self.bool(), []
    def _index(self, e, _):
        p = self.step(self.place(e.of), e)
        if moves(p.type): self.refuse('move.part', 'a value cannot move out of here; copy it or use a reference', e)
        return p.type, []
