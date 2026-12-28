"""Types as they are written."""
from .tree import Node


class Types:
    # Types. `own` allows the self of an interface.
    def type(self, own=False):
        t = self.now; first = self.single(own)
        if self.eat('->'):
            if first.kind != 'group_type': self.refuse('grammar.type', 'parameters stand in parentheses: (Int) -> Int', t.at)
            return Node('arrow', t.at, dict(params=[x for _, x in first.items], gives=self.type()))
        if self.now.kind != '|':
            if first.kind == 'group_type' and len(first.items) == 1 and not first.items[0][0]: return first.items[0][1]
            return first
        kinds = [first]
        while self.eat('|'): kinds.append(self.single(False))
        for k in kinds:
            if k.kind != 'named_type' or len(k.path) > 1: self.refuse('grammar.type', 'an alternative is a capital name, with or without a group', k.at)
        return Node('either', t.at, dict(kinds=kinds))

    def single(self, own=False):
        t = self.now
        if own and self.now.value == 'self': self.next(); return Node('self_type', t.at, dict(how=''))
        if self.eat('&'):
            var = bool(self.eat('var'))
            if own and self.now.value == 'self': self.next(); return Node('self_type', t.at, dict(how='&var' if var else '&'))
            return Node('ref', t.at, dict(var=var, of=self.single()))
        if self.eat('any'): return Node('any_type', t.at, dict(of=self.single()))
        if t.kind in ('big', 'small'): path = self.path(); return Node('named_type', t.at, dict(path=path, items=self.type_items() if self.now.kind == '(' else None))
        if t.kind == '(': return Node('group_type', t.at, dict(items=self.type_items(own)))
        self.refuse('grammar.type', f'a type is needed here, found {self.found()}')

    def type_items(self, own=False):
        def one():
            name = None
            if self.now.kind == 'small' and self.ahead() == ':': name = self.next().value; self.next()
            return name, self.type(own)
        self.need('('); return self.many(')', one)
