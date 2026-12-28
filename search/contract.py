"""What later code may still read after each instruction of the compiler. The search relies on it, so it is tested:
`python3 search/contract.py bin/snacc out` writes a compiler whose programs ruin everything that is declared dead."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).parent.parent; sys.path.insert(0, str(ROOT / 'tests'))
N, A, C, AC, AF, ACF = map(frozenset, ('', 'a', 'c', 'ac', 'af', 'acf'))

# By the names in step.sn. What is not listed is never touched by a rule, and may leave anything behind.
LIVE = dict(Imm=A, Wide=A, Get=A, Set=N, Load=A, Store=N, Push=N, Pop=AC, Move=C, ReadWord=A, ReadByte=A, PutWord=N, PutByte=N, Invert=A, Negate=A,
    JumpZero=N, Jump=A, Drop=A, Leave=A, Add=A, Subtract=A, Multiply=A, Divide=A, Rest=A, Both=A, Either=A, Differ=A, ShiftLeft=A, ShiftRight=A,
    Same=A, Differs=A, Less=A, AtMost=A, More=A, AtLeast=A, FrameAddress=A, GetAt=A, Plus=A, GetOther=AC, PushOther=A, PushFrame=N, PushAt=A,
    PopOther=AC, PopFrame=A, PopAt=A, ByteAt=A, AddChecked=A, SubtractChecked=A, MultiplyChecked=A, NegateChecked=A, CompareFrame=AF,
    JumpOutside=AC, CompareAt=ACF, OtherAt=AC, ItemAddress=A, Scale=AC, Here=A, Reserve=A, Flip=A, PutThrough=N, PutByteThrough=N, PutAt=N,
    PutByteAt=N, PushAround=N, ClearFrame=A, SetOther=AC,
    GetRegister=A, SetRegister=N, GetOtherRegister=AC, SetRegisterOther=A, PushRegister=N, PopRegister=A, CompareRegister=AF, ClearRegister=A)
RUIN = {'a': '48C7C05D5D5D5D', 'c': '48C7C15D5D5D5D', 'f': '4885E4'}     # the flags last: moving leaves them alone
# A jump may arrive somewhere else, so what is dead there is ruined before it.
BEFORE = {'JumpZero': ('4885C0', '0F84', 'ac'), 'Jump': ('', 'E9', 'c')}


def names(files):
    """The instructions in the order of their numbers: the steps, then what the machine has beside them."""
    listed = lambda text, name: re.split(r'\s*\|\s*', re.search(rf'^{name} = (.*?)\n\n', text, re.M | re.S)[1])
    return listed(files['step'], 'Step') + listed(files['x86'], 'Own')


def numbers(files):
    """The number and the form of every instruction."""
    place = {n: i for i, n in enumerate(names(files))}
    return {n: (place[n], h, t) for n, h, t in re.findall(r'code\.form!\(x86\.\w+\(\w+\.(\w+)\), "([0-9A-F]*)", x86\.(\w+)\)', files['x86/forms'])}


def changed(source, *pairs):
    for a, b in pairs:
        assert source.count(a) == 1, a
        source = source.replace(a, b)
    return source


def poisoned(files):
    """The compiler, changed to ruin what is dead after each instruction. It learned nothing, since what is promised is about the plain ones."""
    forms = numbers(files); after = {}; table = files['x86/forms']
    for name, live in LIVE.items():
        number, code, _ = forms[name]
        if name in BEFORE:
            a, b, dead = BEFORE[name]; assert a + b == code, name
            table = changed(table, (f'.{name}), "{code}"', f'.{name}), "{a}{"".join(RUIN[r] for r in dead)}{b}"'))
        elif name != 'Leave': after[number] = ''.join(RUIN[r] for r in 'acf' if r not in live)
    # The ruin follows the value, so the layout has to count it, and a short jump has to reach over it.
    each = 'for i in 0..code.kinds.size() { encode!(code, code.kinds[i], code.values[i], short[i], turned[i]) }'
    image = changed(files['x86/image'], (each, each[:-2] + ', for c in ruin(code.kinds[i]) { code.image.push!(c) } }'),
        ('sizes.push!(form.bytes.size() + width(form.tail))', 'sizes.push!(form.bytes.size() + width(form.tail) + ruin(i).size())'), ('distance < 128', 'distance < 100'))
    image += '\nruin = (kind: Int) -> Text {\n' + ''.join(f'    kind == {n} => _ruin_{h.lower()}\n' for n, h in after.items() if h) + '    ""\n}\n' \
        + ''.join(f'_ruin_{h.lower()} = x86.from_hex("{h}")\n' for h in sorted({h for h in after.values() if h}))
    return {**files, 'x86/forms': table, 'x86/image': image, 'learned': 'forms = ""\nrules = ""\n'}


if __name__ == '__main__':
    import native
    r = native.make(sys.argv[1], poisoned(native.sources()))
    if r.returncode: sys.exit(r.stderr.decode())
    Path(sys.argv[2]).write_bytes(r.stdout); Path(sys.argv[2]).chmod(0o755)
