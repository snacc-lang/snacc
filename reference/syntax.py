"""Reads snacc source exactly as docs/spec/text.md describes it. Slow and plain on purpose: this is the judge."""
from dataclasses import dataclass
from parse import Parser
from parse.tree import Refused

KEYWORDS = {'var', 'if', 'else', 'for', 'while', 'break', 'continue', 'return', 'is', 'in', 'and', 'or', 'not', 'use', 'rule', 'interface', 'any', 'test'}
SYMBOLS = [':=', '->', '=>', '==', '!=', '<=', '>=', '..', '=', ':', '|', '.', '?', '<', '>', '+', '-', '*', '/', '%',
           '&', '(', ')', '[', ']', '{', '}', ',']
# A line that ends in one of these goes on.
OPEN = {'=', ':=', '->', '=>', '==', '!=', '<=', '>=', '<', '>', '+', '-', '*', '/', '%', '..', '|', '.', ':', ',',
        '(', '[', '{', '&', 'is', 'in', 'and', 'or', 'not', 'var', 'if', 'else', 'use', 'rule', 'interface', 'any', 'test'}
# Nothing can begin with one of these, so the line before goes on. A `-`, a `&` and a bracket can.
CONTINUES = {'else', 'and', 'or', 'is', 'in', '|', '.', '?', '=', ':', ':=', '->', '=>', '==', '!=', '<=', '>=', '..', '<', '>', '+', '*', '/', '%'}
ESCAPES = {'n': 10, 't': 9, '"': 34, "'": 39, '\\': 92, '{': 123, '}': 125}


@dataclass
class Token:
    kind: str           # small, big, number, character, text, end, or the symbol or keyword itself
    value: object
    at: tuple
    end: tuple = None


class Tokens(list):
    def append(self, token):
        if token.kind in CONTINUES and self and self[-1].kind == ',' and self[-1].value == 'line': self.pop()
        super().append(token)


def lex(source, line=1, column=1):
    out, i, start = Tokens(), 0, 1 - column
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
        # What was read last ends where the reader stands now.
        if out and out[-1].end is None: out[-1].end = here()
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
    if out and out[-1].end is None: out[-1].end = here()
    out.append(Token('end', None, here()))
    return out


def parse(source): return Parser(lex(source)).file()
