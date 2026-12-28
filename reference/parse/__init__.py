"""Makes a tree from tokens. Each concern of Parser is a file beside this one."""
from .expressions import Expressions
from .files import Files
from .lines import Lines
from .patterns import Patterns
from .tree import Node, Refused
from .types import Types


def spanned(rule):
    """Notes where an expression starts and ends, for what a test says about it. The innermost rule that read it decides."""
    def go(self):
        start = self.now.at; node = rule(self)
        if isinstance(node, Node): node.parts.setdefault('span', (start, self.tokens[self.i - 1].end))
        return node
    return go


for name in ('expr', 'either', 'both', 'compare', 'range', 'sum', 'product', 'prefix', 'postfix', 'atom'): setattr(Expressions, name, spanned(getattr(Expressions, name)))


class Parser(Files, Lines, Patterns, Expressions, Types):
    def __init__(self, tokens): self.tokens, self.i, self.head = tokens, 0, False

    @property
    def now(self): return self.tokens[self.i]
    def ahead(self, n=1): return self.tokens[min(self.i + n, len(self.tokens) - 1)].kind
    def next(self): t = self.now; self.i += t.kind != 'end'; return t
    def eat(self, kind): return self.next() if self.now.kind == kind else None
    def refuse(self, code, text, at=None): raise Refused(code, text, at or self.now.at)

    def found(self): return {'line': 'the end of the line'}.get(self.now.value if self.now.kind == ',' else '', {'end': 'the end of the file'}.get(self.now.kind, self.now.kind))
    def need(self, kind): return self.eat(kind) or self.refuse('grammar.expected', f'expected {kind}, found {self.found()}')

    def lines(self):
        while self.now.kind == ',' and self.now.value == 'line': self.next()

    def many(self, close, item):
        """Items separated by lines or commas, up to a closing bracket."""
        out = []; self.lines(); head, self.head = self.head, False
        while not self.eat(close):
            if self.now.kind == ',': self.refuse('grammar.expected', 'nothing stands before this comma')
            out.append(item())
            if self.now.kind != close:
                self.need(','); self.lines()
                if self.tokens[self.i - 1].value == 'line' and self.eat(','): self.lines()
        self.head = head; return out
