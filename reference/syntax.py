"""Reads snacc source exactly as docs/spec/text.md describes it. Slow and plain on purpose: this is the judge."""
from dataclasses import dataclass, field

KEYWORDS = {'var', 'if', 'else', 'loop', 'break', 'continue', 'return', 'is', 'in', 'and', 'or', 'not', 'use', 'rule', 'interface', 'any'}
SYMBOLS = [':=', '->', '=>', '==', '!=', '<=', '>=', '..', '=', ':', '|', '.', '?', '<', '>', '+', '-', '*', '/', '%',
           '&', '(', ')', '[', ']', '{', '}', ',']
# A line that ends in one of these goes on.
OPEN = {'=', ':=', '->', '=>', '==', '!=', '<=', '>=', '<', '>', '+', '-', '*', '/', '%', '..', '|', '.', ':', ',',
        '(', '[', '{', '&', 'is', 'in', 'and', 'or', 'not', 'var', 'if', 'else', 'use', 'rule', 'interface', 'any'}
ESCAPES = {'n': 10, 't': 9, '"': 34, "'": 39, '\\': 92, '{': 123, '}': 125}


class Refused(Exception):
    """The program is not snacc. Carries a stable code, a sentence and a place."""
    def __init__(self, code, text, at): super().__init__(f'{at[0]}:{at[1]}: {text} [{code}]'); self.code, self.text, self.at = code, text, at


@dataclass
class Token:
    kind: str           # small, big, number, character, text, end, or the symbol or keyword itself
    value: object
    at: tuple


@dataclass
class Node:
    kind: str
    at: tuple
    parts: dict = field(default_factory=dict)
    def __getattr__(self, name):
        try: return self.__dict__['parts'][name]
        except KeyError: raise AttributeError(name) from None


def lex(source, line=1, column=1):
    out, i, start = [], 0, 1 - column
    def here(): return line, i - start + 1
    def refuse(code, text): raise Refused(code, text, here())
    def escape():
        nonlocal i
        c = source[i + 1:i + 2]
        if c == 'x':
            pair = source[i + 2:i + 4]
            if len(pair) != 2 or any(h not in '0123456789abcdefABCDEF' for h in pair): refuse('text.escape', r'\x needs two hex digits')
            i += 4; return bytes([int(pair, 16)])
        if c not in ESCAPES or not c: refuse('text.escape', 'this escape does not exist')
        i += 2; return bytes([ESCAPES[c]])
    while i < len(source):
        c = source[i]
        if c == '\n':
            if out and out[-1].kind not in OPEN: out.append(Token(',', 'line', here()))
            i += 1; line += 1; start = i; continue
        if c in ' \t\r': i += 1; continue
        if source.startswith('//', i):
            while i < len(source) and source[i] != '\n': i += 1
            continue
        at = here()
        if c.isascii() and c.isdigit():
            j = i; base = {'0x': 16, '0b': 2}.get(source[i:i + 2], 10)
            if base != 10: j += 2
            k = j
            while k < len(source) and (source[k].isascii() and source[k].isalnum() or source[k] == '_'): k += 1
            digits = source[j:k]
            if not digits or digits[0] == '_' or digits[-1] == '_' or '__' in digits: refuse('text.number', 'this is not a number')
            try: value = int(digits.replace('_', ''), base)
            except ValueError: refuse('text.number', 'this is not a number')
            if value > 1 << 63: refuse('text.number_size', 'this number does not fit in an Int')
            out.append(Token('number', value, at)); i = k; continue
        if c.isascii() and c.isalpha() or c == '_':
            j = i
            while j < len(source) and (source[j].isascii() and source[j].isalnum() or source[j] == '_'): j += 1
            if source[j:j + 1] == '!' and source[j + 1:j + 2] != '=': j += 1
            word = source[i:j]; i = j
            bare = word.lstrip('_').rstrip('!')
            if bare and (bare[0].isupper() and ('_' in bare or word[-1] == '!') or not bare[0].isupper() and bare != bare.lower()): raise Refused('name.case', 'kinds are written LikeThis, everything else like_this', at)
            kind = word if word in KEYWORDS else '_' if word == '_' else 'big' if word.lstrip('_')[:1].isupper() else 'small'
            out.append(Token(kind, word, at)); continue
        if c == "'":
            i += 1
            if source[i:i + 1] in ('', '\n', "'"): refuse('text.character', 'a character is one byte between quotes')
            if source[i] == '\\': value = escape()
            else: value = source[i].encode(); i += 1
            if len(value) != 1 or source[i:i + 1] != "'": refuse('text.character', 'a character is one byte between quotes')
            i += 1; out.append(Token('character', value[0], at)); continue
        if c == '"':
            i += 1; parts, run = [], b''
            while True:
                d = source[i:i + 1]
                if d in ('', '\n'): raise Refused('text.unclosed', 'this text does not end on its line', at)
                if d == '"': i += 1; break
                if d == '\\': run += escape(); continue
                if d == '}': refuse('text.brace', r'a } in a text is written \}')
                if d == '{':
                    # The part in braces is a block; find its end by reading tokens.
                    parts.append(run); run = b''; depth, j, quote = 0, i, False
                    while True:
                        e = source[j:j + 1]
                        if e in ('', '\n'): raise Refused('text.unclosed', 'this text does not end on its line', at)
                        if e == '\\' and quote: j += 2; continue
                        if e == '"': quote = not quote
                        if not quote: depth += (e == '{') - (e == '}')
                        j += 1
                        if depth == 0: break
                    inner = Parser(lex(source[i:j], line, i - start + 1)); parts.append(inner.block()); inner.need('end'); i = j; continue
                run += d.encode(); i += 1
            parts.append(run); out.append(Token('text', parts, at)); continue
        for s in SYMBOLS:
            if source.startswith(s, i): out.append(Token(s, s, at)); i += len(s); break
        else: refuse('text.symbol', f'{c!r} has no meaning in snacc')
    out.append(Token('end', None, here()))
    return out


COMPARE = {'==', '!=', '<', '<=', '>', '>='}


class Parser:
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

    # Blocks and their lines.
    def block(self): at = self.need('{').at; return Node('block', at, dict(lines=self.many('}', self.line)))

    def line(self):
        t = self.now
        if self.eat('var'):
            name = self.need('small').value; type = self.type() if self.eat(':') else None
            self.need('='); return Node('variable', t.at, dict(name=name, type=type, value=self.expr()))
        if t.kind == 'if': return self.if_()
        if self.eat('loop'):
            if self.now.kind in ('small', '_') and self.ahead() == 'in':
                name = self.next(); self.next(); over = self.condition()
                return Node('each', t.at, dict(name=name.value, name_at=name.at, over=over, body=self.block()))
            return Node('loop', t.at, dict(test=None if self.now.kind == '{' else self.condition(), body=self.block()))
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

    def small(self, t):
        if t.kind == 'number' and t.value == 1 << 63: self.refuse('text.number_size', 'this number does not fit in an Int', t.at)

    def path_of(self, e):
        if e.kind == 'kind': return [e.name]
        if e.kind == 'part' and e.name.lstrip('_')[:1].isupper():
            path, of = [e.name], e.of
            while of.kind == 'part': path.insert(0, of.name); of = of.of
            if of.kind == 'name': return [of.name] + path

    def pattern_items(self, items): return [(n, self.pattern_of(e)) for n, e in items]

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


def parse(source): return Parser(lex(source)).file()
