"""Escapes, characters and numbers as they are written."""
from suite import Case
from .asks import HIGH, LOW, batches


def characters():
    good = {'n': 10, 'r': 13, 't': 9, '"': 34, "'": 39, '\\': 92, '{': 123, '}': 125}
    for i in range(32, 127):
        c = chr(i)
        if c == 'x': continue
        if c in good: yield Case(f'escape {c}', {'main': ''}, [(f"int('\\{c}')", '=', str(good[c])), (f'int("\\{c}"[0])', '=', str(good[c])), (f'"\\{c}".len()', '=', '1')], where='characters')
        else: yield Case(f'escape {c}', {'main': f'a := 1\nb := "\\{c}" // here'}, refused='lexer.escape', line=2, where='characters')
    yield from batches('characters', 'every byte', [(f"int('\\x{i:02{k}}')", '=', str(i)) for i in range(256) for k in 'xX'])
    plain = [i for i in range(32, 127) if chr(i) not in '\'\\']; yield from batches('characters', 'plain characters', [(f"int('{chr(i)}')", '=', str(i)) for i in plain])
    known = set('@=:|.?<>+-*/%&()[]{},"\'_') | set(map(chr, range(48, 58))) | set(map(chr, range(65, 91))) | set(map(chr, range(97, 123)))
    for i in range(33, 127):
        if chr(i) not in known: yield Case(f'symbol {chr(i)}', {'main': f'a := 1\nb := {chr(i)} // here'}, refused='lexer.symbol', line=2, where='characters')
    for t, v in {'0': 0, '007': 7, '1_000': 1000, '0xFF': 255, '0xff': 255, '0b101': 5, '0x7FFF_FFFF_FFFF_FFFF': HIGH, str(HIGH): HIGH, '-' + str(1 << 63): LOW}.items(): yield Case(f'number {t}', {'main': ''}, [(t, '=', str(v))], where='characters')
    for t in ('1_', '1__0', '0x', '0b2', '0xG', '12a', '0b', '1_a', '0x_1'): yield Case(f'number {t}', {'main': f'a := 1\nb := {t} // here'}, refused='lexer.number', line=2, where='characters')
    for t in (str(1 << 64), '0x10000000000000000', str(1 << 70), '-' + str((1 << 63) + 1)): yield Case(f'number {t}', {'main': f'a := 1\nb := {t} // here'}, refused='lexer.number_size', line=2, where='characters')
