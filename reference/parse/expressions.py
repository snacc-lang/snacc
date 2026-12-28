"""Expressions, and the groups of items they pass."""
from .tree import Node


COMPARE = {'==', '!=', '<', '<=', '>', '>='}


class Expressions:
    def small(self, t):
        if t.kind == 'number' and t.value == 1 << 63: self.refuse('text.number_size', 'this number does not fit in an Int', t.at)

    # Expressions, loosest first.
    def expr(self):
        t = self.now
        if self.eat('return'):
            stop = self.now.kind in (',', '}', ')', ']', 'end')
            return Node('return', t.at, dict(value=None if stop else self.expr()))
        if t.kind in ('break', 'continue'): self.next(); return Node(t.kind, t.at)
        return self.either()

    def either(self):
        left = self.both(); word = self.now.kind
        while self.now.kind in ('and', 'or'):
            if self.now.kind != word: self.refuse('operator.and_or', 'put parentheses around the part that belongs together')
            t = self.next(); left = Node(word, t.at, dict(a=left, b=self.both()))
        return left

    def both(self):
        t = self.now
        return Node('not', t.at, dict(a=self.both())) if self.eat('not') else self.compare()

    def compare(self):
        left = self.range(); t = self.now
        if t.kind in COMPARE: self.next(); left = Node('operator', t.at, dict(op=t.kind, a=left, b=self.range()))
        elif self.eat('is'):
            if self.eat('{'): left = Node('choose', t.at, dict(value=left, choices=self.many('}', self.choice)))
            else: left = Node('fits', t.at, dict(value=left, pattern=self.pattern()))
        if self.now.kind in COMPARE or self.now.kind == 'is': self.refuse('operator.chain', 'compare two things at a time and join them with and')
        return left

    def choice(self):
        at = self.now.at; pattern = self.pattern(); test = self.either() if self.eat('and') else None
        self.need('=>'); value = self.expr()
        return Node('choice', at, dict(pattern=pattern, test=test, value=self.change(value) if self.now.kind == ':=' else value))

    def range(self):
        left = self.sum(); t = self.now
        return Node('range', t.at, dict(a=left, b=self.sum())) if self.eat('..') else left

    def sum(self):
        left = self.product()
        while self.now.kind in ('+', '-'): t = self.next(); left = Node('operator', t.at, dict(op=t.kind, a=left, b=self.product()))
        return left

    def product(self):
        left = self.prefix(); seen = None
        while self.now.kind in ('*', '/', '%'):
            t = self.next()
            if seen and '%' in (seen, t.kind): self.refuse('operator.remainder', 'put parentheses around the part that belongs together', t.at)
            seen = t.kind; left = Node('operator', t.at, dict(op=t.kind, a=left, b=self.prefix()))
        return left

    def prefix(self):
        t = self.now
        if self.eat('-'):
            if self.now.kind == 'number': self.now.value = -self.now.value; self.now.kind = 'minus'; return self.postfix()
            return Node('negate', t.at, dict(a=self.prefix()))
        if self.eat('&'):
            var = bool(self.eat('var')); of = self.prefix()
            if var: self.place(of)
            return Node('lend', t.at, dict(var=var, of=of))
        return self.postfix()

    def postfix(self):
        e = self.atom()
        while True:
            t = self.now
            if self.eat('.'):
                if self.now.kind not in ('small', 'big'): self.need('small')
                e = Node('part', t.at, dict(of=e, name=self.next().value))
            elif self.eat('['): i = self.expr(); self.lines(); self.need(']'); e = Node('index', t.at, dict(of=e, which=i))
            elif t.kind == '(': e = Node('call', t.at, dict(of=e, items=self.items()))
            elif self.eat('?'): e = Node('pass', t.at, dict(of=e))
            else: return e

    def named_items(self, item):
        def one():
            name = None
            if self.now.kind == 'small' and self.ahead() == '=': name = self.next().value; self.next()
            return name, item()
        self.need('('); items = self.many(')', one); names = [n for n, _ in items if n]
        if len(names) != len(set(names)): self.refuse('group.twice', 'a name is given twice', items[-1][1].at)
        if any(a[0] and not b[0] for a, b in zip(items, items[1:])): self.refuse('group.order', 'named parts come after unnamed ones', items[-1][1].at)
        return items
    def items(self): return self.named_items(self.expr)

    def function_ahead(self):
        a, b, c, d = (self.ahead(n) for n in (1, 2, 3, 4)); word = lambda n: self.tokens[min(self.i + n, len(self.tokens) - 1)].value
        if a == ')': return b == '->' or b == '{' and not self.head
        return a in ('small', '_') and (b == ':' or word(1) == 'self' and b in (',', ')')) or a == '&' and (word(2) == 'self' or b == 'var' and word(3) == 'self')

    def params(self):
        self.need('(')
        def one():
            at = self.now.at; ref = bool(self.eat('&')); var = ref and bool(self.eat('var')); name = self.need('small').value
            if name == 'self' and self.now.kind != ':': return Node('param', at, dict(name='self', type=None, how='&var' if var else '&' if ref else ''))
            if ref: self.refuse('grammar.expected', 'the & belongs to the type: name: &Type', at)
            self.need(':'); return Node('param', at, dict(name=name, type=self.type(), how=None))
        return self.many(')', one)

    def atom(self):
        t = self.now
        if t.kind == '(' and self.function_ahead():
            params = self.params(); return Node('function', t.at, dict(params=params, gives=self.type() if self.eat('->') else None, body=self.block()))
        if t.kind == 'minus': self.next(); return Node('number', t.at, dict(value=t.value))
        if self.eat('use'):
            path = self.now
            if not self.eat('text'): self.refuse('grammar.expected', 'the name of a file is needed here, as a text')
            if len(path.value) != 1: self.refuse('grammar.expected', 'the name of a file is a plain text, without { } parts', path.at)
            return Node('content', t.at, dict(path=path.value[0].decode(), path_at=path.at))
        if t.kind in ('number', 'character', 'text'): self.small(t); self.next(); return Node(t.kind, t.at, dict(value=t.value))
        if t.kind == 'small': self.next(); return Node('name', t.at, dict(name=t.value))
        if t.kind == 'big': self.next(); return Node('kind', t.at, dict(name=t.value))
        if t.kind == '_': self.next(); return Node('any', t.at)
        if t.kind == '{': return self.block()
        if t.kind == '(':
            items = self.items()
            if len(items) == 1 and not items[0][0]: return Node('parens', t.at, dict(of=items[0][1])) if items[0][1].kind in ('fits', 'and') else items[0][1]
            if any(n for n, _ in items) and not all(n for n, _ in items): self.refuse('group.order', 'name all parts of a group or none', t.at)
            return Node('group', t.at, dict(items=items))
        if self.eat('['): return Node('list', t.at, dict(items=self.many(']', self.expr)))
        self.refuse('grammar.value', f'a value is needed here, found {self.found()}')
