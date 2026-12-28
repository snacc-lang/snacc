"""What later code may still read after each instruction of the compiler. The search relies on it, so it is tested:
`python3 search/contract.py bin/snacc out` writes a compiler whose programs ruin everything that is declared dead."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).parent.parent; sys.path.insert(0, str(ROOT / 'tests'))
N, A, C, AC, AF, ACF = map(frozenset, ('', 'a', 'c', 'ac', 'af', 'acf'))

# By the names in x86.sn. What is not listed is never touched by a rule, and may leave anything behind.
LIVE = dict(imm=A, wide=A, get=A, set=N, load=A, store=N, push=N, pop=AC, move=C, word=A, byte=A, put_word=N, put_byte=N, invert=A, negate=A,
    jump_zero=N, jump=A, drop=A, leave=A, add=A, subtract=A, multiply=A, divide=A, rest=A, both=A, either=A, differ=A, shift_left=A, shift_right=A,
    equal=A, differs=A, less=A, at_most=A, more=A, at_least=A, frame_address=A, get_at=A, plus=A, get_other=AC, push_other=A, push_frame=N, push_at=A,
    pop_other=AC, pop_frame=A, pop_at=A, byte_at=A, add_checked=A, subtract_checked=A, multiply_checked=A, negate_checked=A, compare_frame=AF,
    jump_outside=AC, compare_at=ACF, other_at=AC, item_address=A, scale=AC, here=A, reserve=A, flip=A, put_through=N, put_byte_through=N, put_at=N,
    put_byte_at=N, push_around=N, clear_frame=A,
    get_register=A, set_register=N, get_other_register=AC, set_register_other=A, push_register=N, pop_register=A, compare_register=AF, clear_register=A)
RUIN = {'a': '48C7C05D5D5D5D', 'c': '48C7C15D5D5D5D', 'f': '4885E4'}     # the flags last: moving leaves them alone
# A jump may arrive somewhere else, so what is dead there is ruined before it.
BEFORE = {'jump_zero': ('4885C0', '0F84', 'ac'), 'jump': ('', 'E9', 'c')}


def numbers(source):
    """The number and the form of every instruction in x86.sn."""
    kinds = {n: int(k) for n, k in re.findall(r'^(\w+) = (\d+)$', source, re.M)}
    return {n: (kinds[n], h, t) for n, h, t in re.findall(r'self\.form!\((\w+), "([0-9A-F]*)", (\w+)\)', source)}


def poisoned(source):
    forms = numbers(source); after = {}
    for name, live in LIVE.items():
        number, code, _ = forms[name]
        if name in BEFORE:
            a, b, dead = BEFORE[name]; assert a + b == code, name
            source = source.replace(f'self.form!({name}, "{code}"', f'self.form!({name}, "{a}{"".join(RUIN[r] for r in dead)}{b}"')
        elif name != 'leave': after[number] = ''.join(RUIN[r] for r in 'acf' if r not in live)
    # The ruin follows the value, so the layout has to count it, and a short jump has to reach over it.
    old = 'loop i in 0..self.kinds.size() { self.encode!(self.kinds[i], self.values[i], short[i] == 1) }'
    for a, b in ((old, old[:-2] + ', loop c in ruin(self.kinds[i]) { self.image.push!(c) } }'),
            ('sizes.push!(form.bytes.size() + rest_size)', 'sizes.push!(form.bytes.size() + rest_size + ruin(i).size())'),
            ('distance < 128', 'distance < 100')):
        assert source.count(a) == 1, a
        source = source.replace(a, b)
    return source + '\nruin = (kind: Int) -> Text {\n' + ''.join(f'    kind == {n} => _ruin_{h.lower()}\n' for n, h in after.items() if h) + '    ""\n}\n' \
        + ''.join(f'_ruin_{h.lower()} = from_hex("{h}")\n' for h in sorted({h for h in after.values() if h}))


if __name__ == '__main__':
    import native
    files = {p.stem: p.read_text() for p in (ROOT / 'compiler').glob('*.sn')}; files['x86'] = poisoned(files['x86']); files['learned'] = 'forms = ""\nrules = ""\n'
    r = native.start(sys.argv[1], native.bundle(files))
    if r.returncode: sys.exit(r.stderr.decode())
    Path(sys.argv[2]).write_bytes(r.stdout); Path(sys.argv[2]).chmod(0o755)
