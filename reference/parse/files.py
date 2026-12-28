"""What stands in a file: uses, rules, types and definitions."""
from .tree import Node


class Files:
    # Files.
    def file(self): return Node('file', (1, 1), dict(items=self.many('end', self.file_item)))

    def file_item(self):
        t = self.now
        if self.eat('use'):
            path = [self.need('small').value]
            while self.eat('.'): path.append(self.need('small').value)
            return Node('use', t.at, dict(path=path))
        if self.eat('test'): return self.test_item(t)
        if t.kind == 'big':
            self.next(); of = self.params_of()
            if self.eat('{'): return Node('adds', t.at, dict(path=[t.value], of=of, members=self.many('}', self.named)))
            self.need('=')
            if self.eat('interface'):
                def member(): m = self.now; name = self.need('small').value; self.need(':'); return Node('member', m.at, dict(name=name, type=self.type(own=True)))
                self.need('{'); return Node('interface', t.at, dict(name=t.value, of=of, members=self.many('}', member)))
            small = lambda what: self.refuse('name.case', f'{t.value} is {what}, so it is written in small letters', t.at)
            if self.now.kind in ('number', 'character', 'text', '['): small('a value')
            type = self.type(); members = []
            if type.kind == 'arrow': small('a function')
            if self.eat('{'): members = self.many('}', self.named)
            return Node('kind_of', t.at, dict(name=t.value, of=of, type=type, members=members))
        if t.kind == 'small' and self.ahead() == '.':
            path = [self.need('small').value]
            while self.eat('.') and self.now.kind != 'big': path.append(self.need('small').value)
            path.append(self.need('big').value); of = self.params_of(); self.need('{')
            return Node('adds', t.at, dict(path=path, of=of, members=self.many('}', self.named)))
        return self.named()

    def test_item(self, t):
        name = self.now
        if not self.eat('text'): self.refuse('grammar.expected', 'test takes the name of the test as a text, so it cannot be a name itself')
        if len(name.value) != 1: self.refuse('grammar.expected', 'the name of a test is a plain text, without { } parts', name.at)
        body = self.block(); self.claims(body)
        return Node('test', t.at, dict(name=name.value[0], named_at=name.at, body=body))

    def claims(self, n):
        """Marks the lines of a test that have to hold: its own, and those of the ifs and loops in it."""
        if n.kind == 'if':
            self.claims(n.body)
            if n.other: self.claims(n.other)
        elif n.kind in ('loop', 'each'): self.claims(n.body)
        elif n.kind == 'block':
            for line in n.lines:
                if line.kind in ('if', 'loop', 'each'): self.claims(line)
                elif line.kind not in ('arm', 'define', 'variable', 'change'): line.parts['claim'] = True

    def named(self):
        t = self.now
        if t.kind != 'small': self.refuse('grammar.file', 'only definitions stand here')
        self.next(); of = self.params_of(); type = self.type() if self.eat(':') else None
        if self.now.kind != '=': self.refuse('grammar.file', 'only definitions stand here')
        self.next(); return Node('named', t.at, dict(name=t.value, of=of, type=type, value=self.expr()))

    def params_of(self):
        if not self.eat('('): return []
        def bound():
            if self.now.kind not in ('big', 'small'): self.refuse('grammar.type', f'an interface is needed here, found {self.found()}')
            return self.single()
        def one():
            t = self.need('big'); bounds = []
            if self.eat(':'):
                bounds.append(bound())
                while self.eat('+'): bounds.append(bound())
            return t.value, bounds
        return self.many(')', one)
