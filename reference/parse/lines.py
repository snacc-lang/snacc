"""Blocks and their lines."""
from .tree import Node


class Lines:
    # Blocks and their lines.
    def block(self): at = self.need('{').at; return Node('block', at, dict(lines=self.many('}', self.line)))

    def line(self):
        t = self.now
        if t.kind == 'test': self.refuse('grammar.file', 'a test stands in a file, outside every type and block')
        if self.eat('var'):
            name = self.need('small').value; type = self.type() if self.eat(':') else None
            self.need('='); return Node('variable', t.at, dict(name=name, type=type, value=self.expr()))
        if t.kind == 'if': return self.if_()
        if self.eat('for'):
            left = self.condition(); self.now.kind == 'in' or self.refuse('grammar.expected', 'for goes through something')
            left = self.pattern_of(left); self.next(); over = self.condition()
            return Node('each', t.at, dict(left=left, over=over, body=self.block()))
        if self.eat('while'):
            test = self.condition()
            if self.now.kind == 'in': self.refuse('grammar.expected', 'while takes a condition')
            # Only a break ends `while True`, so it is a loop without a test.
            endless = test.kind == 'kind' and test.name == 'True'
            return Node('loop', t.at, dict(test=None if endless else test, body=self.block()))
        left = self.expr()
        if self.now.kind == '|': left = self.joined(left)
        if self.eat('=>'): return Node('arm', t.at, dict(test=left, value=self.expr()))
        if self.now.kind == ':=': return self.change(left)
        type = None
        if self.now.kind == ':':
            if left.kind != 'name': self.refuse('grammar.pattern', 'only a name can be given a type')
            self.next(); type = self.type()
            if self.now.kind != '=': self.need('=')
        if self.eat('='):
            left = self.pattern_of(left); value = self.expr(); otherwise = None
            if self.eat('else'): self.need('=>'); otherwise = self.expr()
            return Node('define', t.at, dict(left=left, type=type, value=value, otherwise=otherwise))
        return left

    def condition(self):
        if self.now.kind == '{': self.refuse('grammar.value', 'a condition comes before the block')
        self.head = True; e = self.expr(); self.head = False; return e

    def if_(self):
        at = self.need('if').at; test = self.condition(); body = self.block(); other = None
        if self.eat('else'): other = self.if_() if self.now.kind == 'if' else self.block()
        return Node('if', at, dict(test=test, body=body, other=other))

    def change(self, left): self.place(left); at = self.need(':=').at; return Node('change', at, dict(place=left, value=self.expr()))

    def place(self, e):
        if e.kind != 'name' and not (e.kind in ('part', 'index') and self.place(e.of)): self.refuse('grammar.place', 'only a name, or a part of one, can be changed or lent', e.at)
        return True

    def joined(self, left): self.refuse('grammar.expected', '| joins patterns inside is, or alternatives of a type')
