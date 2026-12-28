"""Patterns, also those that were first read as expressions."""
from .tree import Node


class Patterns:
    def pattern_of(self, e):
        """An expression that turned out to be the left side of a definition."""
        at = e.at
        if e.kind == 'name': return Node('bind', at, dict(name=e.name))
        if e.kind == 'any': return Node('any', at)
        if e.kind == 'number': return Node('literal', at, dict(value=e.value, type='Int'))
        if e.kind == 'character': return Node('literal', at, dict(value=e.value, type='Byte'))
        path = self.path_of(e)
        if path: return Node('shape', at, dict(path=path, items=None))
        if e.kind == 'group': return Node('group', at, dict(items=self.pattern_items(e.items)))
        if e.kind == 'call' and self.path_of(e.of): return Node('shape', at, dict(path=self.path_of(e.of), items=self.pattern_items(e.items)))
        self.refuse('grammar.pattern', 'this cannot stand left of =', at)

    def path_of(self, e):
        if e.kind == 'kind': return [e.name]
        if e.kind == 'part' and e.name.lstrip('_')[:1].isupper():
            path, of = [e.name], e.of
            while of.kind == 'part': path.insert(0, of.name); of = of.of
            if of.kind == 'name': return [of.name] + path

    def pattern_items(self, items): return [(n, self.pattern_of(e)) for n, e in items]

    # Patterns.
    def pattern(self):
        at = self.now.at; ways = [self.one()]
        while self.eat('|'): ways.append(self.one())
        return ways[0] if len(ways) == 1 else Node('ways', at, dict(ways=ways))

    def one(self):
        t = self.now
        if self.eat('_'): return Node('any', t.at)
        if t.kind == 'small' and self.ahead() != '.': self.next(); return Node('bind', t.at, dict(name=t.value))
        if t.kind in ('number', 'character', 'text', '-'):
            minus = self.eat('-'); v = self.now
            if minus and v.kind != 'number': self.need('number')
            if not minus: self.small(v)
            self.next()
            if v.kind == 'text' and len(v.value) != 1: self.refuse('grammar.pattern', 'a text in a pattern has no { } part', t.at)
            return Node('literal', t.at, dict(value=v.value[0] if v.kind == 'text' else -v.value if minus else v.value, type={'number': 'Int', 'character': 'Byte', 'text': 'Text'}[v.kind]))
        if t.kind in ('big', 'small'): path = self.path(); return Node('shape', t.at, dict(path=path, items=self.named_items(self.pattern) if self.now.kind == '(' else None))
        if t.kind == '(':
            items = self.named_items(self.pattern)
            return items[0][1] if len(items) == 1 and not items[0][0] else Node('group', t.at, dict(items=items))
        self.refuse('grammar.pattern', f'a pattern is needed here, found {self.found()}')

    def path(self):
        path = []
        while self.now.kind == 'small': path.append(self.next().value); self.need('.')
        return path + [self.need('big').value]
