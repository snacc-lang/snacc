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
        if self.eat('rule'):
            params, body = self.params(), self.block()
            if len(body.lines) != 1 or body.lines[0].kind != 'arm': self.refuse('grammar.file', 'a rule holds one arm: this => that', t.at)
            return Node('rule', t.at, dict(params=params, body=body))
        if t.kind == 'big':
            self.next(); of = self.params_of(); self.need('=')
            if self.eat('interface'):
                def member(): m = self.now; name = self.need('small').value; self.need(':'); return Node('member', m.at, dict(name=name, type=self.type(own=True)))
                self.need('{'); return Node('interface', t.at, dict(name=t.value, of=of, members=self.many('}', member)))
            small = lambda what: self.refuse('name.case', f'{t.value} is {what}, so it is written in small letters', t.at)
            if self.now.kind in ('number', 'character', 'text', '['): small('a value')
            type = self.type(); members = []
            if type.kind == 'arrow': small('a function')
            if self.eat('{'): members = self.many('}', self.named)
            return Node('kind_of', t.at, dict(name=t.value, of=of, type=type, members=members))
        return self.named()

    def named(self):
        t = self.now
        if t.kind != 'small': self.refuse('grammar.file', 'only definitions stand here')
        self.next(); of = self.params_of(); type = self.type() if self.eat(':') else None
        if self.now.kind != '=': self.refuse('grammar.file', 'only definitions stand here')
        self.next(); return Node('named', t.at, dict(name=t.value, of=of, type=type, value=self.expr()))

    def params_of(self):
        if not self.eat('('): return []
        def one(): t = self.need('big'); return t.value, self.need('big').value if self.eat(':') else None
        return self.many(')', one)
