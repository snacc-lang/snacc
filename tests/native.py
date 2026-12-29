"""Judges a case with a compiled compiler: `compiler(bundle) -> machine code`, then the machine code itself runs."""
import functools, os, re, struct, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).parent.parent
TOP = ROOT / 'compiler'
HELD = {p.relative_to(TOP).as_posix(): p.read_text() for p in sorted([TOP / 'core.sn', *(TOP / 'core').glob('*.sn'), *(TOP / 'std').rglob('*.sn')])}
STD = [n.removesuffix('.sn') for n in HELD if n.startswith('std/')]
# Where core and std come from: as they stand here, seen from the root, so that places in them read the same everywhere.
LIBRARY = 'compiler'
# The same runtime with a guard: every piece of memory remembers its size, is poisoned when it is given back and never used again.
GUARD = '''
_allocate := (count: int) -> int {
    at := _give(count + 16)
    raw.put(at, count)
    raw.put(at + 8, 7777)
    raw.put(raw.heap() + 1016, raw.word(raw.heap() + 1016) + count + 1)
    at + 16
}
_free := (at: int, count: int) {
    if raw.word(at - 8) != 7777 or raw.word(at - 16) != count { _end("panic: memory was given back wrongly [guard]") }
    raw.put(at - 8, 0)
    for i in 0..count / 8 { raw.put(at + i * 8, 0x5D5D5D5D5D5D5D5D) }
    raw.put(raw.heap() + 1016, raw.word(raw.heap() + 1016) - count - 1)
}
'''
def write(files, top):
    """These files in a directory. Several programs may do this at once, so that no file is ever there in part."""
    for n, t in files.items():
        p = top / n; p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists() and p.read_text() == t: continue
        half = p.with_name(f'{p.name}.{os.getpid()}'); half.write_text(t); half.replace(p)
    return str(top)
@functools.cache
def guarded():
    out = dict(HELD)
    for a, b in (('_allocate := (count', '_give := (count'), ('_free := (at', '_take := (at'), ('    args := (&self) -> List(str) {', '    live := (&self) -> int { raw.word(raw.heap() + 1016) }\n    args := (&self) -> List(str) {')):
        found = [n for n, t in out.items() if n.startswith('core') for _ in range(t.count(a))]
        if len(found) != 1: raise ValueError(f'core has no single {a!r} to guard')
        out[found[0]] = out[found[0]].replace(a, b)
    out['core.sn'] += GUARD
    return out
GUARDED = write(guarded(), ROOT / 'bin/guarded')
SECONDS = 20
PICK = '''
asked_number := (digits: List(u8)) -> int {
    var n := 0
    for c in digits { n = n * 10 + (c - '0') }
    n
}
'''


def sources():
    """The compiler, by module path. The library is only held by it, and so is what is no source."""
    return {**{p.relative_to(TOP).with_suffix('').as_posix(): p.read_text() for p in sorted(TOP.rglob('*.sn')) if p.relative_to(TOP).as_posix() not in HELD}, **HELD, **{p.relative_to(TOP).as_posix(): p.read_text() for p in sorted(TOP.rglob('*.txt'))}}
def bundle(files):
    """One input: main first, every other file after a line with its name."""
    # A file that is not snacc is held as a text, and its path stands in quotes.
    return (files['main'] + ''.join(f'\n--- {n}.sn\n{t}' if '.' not in n else f'\n--- "{n}"\n{t}' for n, t in files.items() if n != 'main')).encode()
def start(program, given=b''):
    return subprocess.run([program], input=given, capture_output=True, timeout=SECONDS)
def make(compiler, files, library=LIBRARY, more=(), command='build'):
    """The compiler reads the files from its input and writes the program to its output."""
    return subprocess.run([Path(compiler).resolve(), command, '-', *(['--library', library] if library else []), *more], cwd=ROOT, input=bundle(files), capture_output=True, timeout=SECONDS)
def code(error):
    """The code at the end of a refusal or of a stop."""
    m = re.search(rb'\[([a-z_.]+)\]$', error.partition(b'\n')[0]); return m[1].decode() if m else 'panic' if error.startswith(b'panic: ') else f'nothing it says: {error!r}'


def places(error):
    """The places a stopped program names, as a case writes them: without the name of its own file, and only those of the case."""
    out = []
    for line in error.decode(errors='replace').splitlines()[1:]:
        said = line.strip().removeprefix('main.sn:').removeprefix('tested.sn:')
        if re.search(r' in ask_\d+$', said): break
        out.append(said.removeprefix('and '))
    return out


def tested(program, c):
    from suite import untraced
    r = subprocess.run([program, c.tests][:2 if c.tests else 1], input=b'', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=SECONDS)
    if (untraced(r.stdout), r.returncode) != (c.prints, c.code): return f'says {r.stdout!r} and ends with {r.returncode}, not {c.prints!r} and {c.code}'


def judge(compiler, c):
    """None when the case holds, else what went wrong."""
    if c.tests is not None and not c.refused: return built(compiler, c.files, lambda p: tested(p, c), library=GUARDED, more=['--tests'])
    if c.asks and not c.refused:
        # The questions go into the file itself, so that they see its private names; a small main picks one by number.
        asked = c.files['main'] + ''.join(f'\nask_{i} := () -> bool {{ ({e}) == ({a}) }}' if k == '=' else f'\nask_{i} := () {{ _ = {e} }}' for i, (e, k, a) in enumerate(c.asks))
        equal = [i for i, (_, k, _) in enumerate(c.asks) if k == '=']; stops = [i for i, (_, k, _) in enumerate(c.asks) if k == 'panics']
        # Without a main of its own the file gets the small one. Otherwise it moves to a file of another name.
        own = re.search(r'^main := ', asked, re.M); at = 'tested.' if own else ''
        main = ('use tested\n' if own else asked + '\n') + PICK + 'main := (sys: System) -> int {\n    n := asked_number(sys.stdin.read(20).or([]))\n' \
            + f'    if n == {len(c.asks)} {{\n' + ''.join(f'        holds_{i} := {at}ask_{i}()\n        before_{i} := sys.live()\n        _ = {at}ask_{i}()\n        sys.stdout.print({{ not holds_{i} => "0", sys.live() == before_{i} => "1", "L" }})\n' for i in equal) + '    }\n' \
            + ''.join(f'    if n == {i} {{ {at}ask_{i}() }}\n' for i in stops) + '    0\n}\n'
        wrong = built(compiler, {**c.files, 'main': main, **({'tested': asked} if own else {})}, lambda p: answers(p, c, equal, stops), library=GUARDED)
        if wrong or c.prints is None: return wrong
    if c.asked: return viewed(compiler, c)
    return built(compiler, c.files, (lambda p: printed(p, c)) if c.prints is not None else None, c)


def helped(compiler, files, library, said):
    """Writes what each help of a refusal says to write, and again while the same mistake stands there once more. It has to be gone then."""
    def about(said): head = said.partition('\n')[0]; return head.split(':')[:2], head.rpartition(' ')[2]
    for n, _ in enumerate(HELP.findall(said)):
        now, still = dict(files), said
        for _ in range(4):
            helps = HELP.findall(still)
            if about(still) != about(said) or not helps: break
            what, where, line, text = helps[min(n, len(helps) - 1)]; home = where or still.partition('.sn:')[0]
            lines = now[home].split('\n'); lines[int(line) - 1] = text; now[home] = '\n'.join(lines)
            still = make(compiler, now, library).stderr.decode(errors='replace')
        if about(still) == about(said): return f'the help does not help: {what}: {text}: still {still}'
HELP = re.compile(r'^  try: (.*?)(?:, at (\S+)\.sn:\d+:\d+)?\n    (\d+) \| (.*)$', re.M)
def viewed(compiler, c):
    """What the compiler says when it is asked about a program, where the answer names a line of it."""
    r = make(compiler, c.files, more=c.asked[1:], command=c.asked[0])
    said = b''.join(l + b'\n' for l in r.stdout.splitlines() if not re.search(rb'\b(?:core|std)[./]', l))
    if r.returncode or (said or b'\n') != c.prints: return f'asked for {" ".join(c.asked)}: ends with {r.returncode} and says {said.decode()!r}, not {c.prints.decode()!r}'
def built(compiler, files, then, c=None, library=LIBRARY, more=()):
    try: r = make(compiler, files, library, more)
    except subprocess.TimeoutExpired: return 'the compiler does not end'
    said = r.stderr.decode(errors='replace').strip()
    if r.returncode not in (0, 1, 101): return f'the compiler ends with {r.returncode}: {said[:300]}'
    if c and c.refused:
        if r.returncode == 0: return f'accepted, but should be refused with {c.refused}'
        if code(r.stderr) != c.refused: return f'refused: {said}, not with {c.refused}'
        m = re.match(r'\S+?\.sn:(\d+):(\d+): ', said)
        if not m: return f'refused without a place: {said}'
        if c.line and int(m[1]) != c.line: return f'refused at line {m[1]}, not {c.line}: {said}'
        if c.column and int(m[2]) != c.column: return f'refused at column {m[2]}, not {c.column}: {said}'
        return helped(compiler, files, library, said)
    if r.returncode: return f'refused: {said}'
    if not then: return None
    fd, name = tempfile.mkstemp(dir='/dev/shm')
    try:
        os.write(fd, r.stdout); os.fchmod(fd, 0o700); os.close(fd); return then(name)
    except subprocess.TimeoutExpired: return 'the program does not end'
    finally: os.unlink(name)


def answers(program, c, equal, stops):
    if equal:
        r = start(program, str(len(c.asks)).encode())
        for k, i in enumerate(equal):
            if k >= len(r.stdout): return f'{c.asks[i][0]}: ends with {r.returncode}: {r.stderr.decode(errors="replace").strip()}'
            if r.stdout[k:k + 1] == b'L': return f'{c.asks[i][0]}: memory is not given back'
            if r.stdout[k:k + 1] != b'1': return f'{c.asks[i][0]}: is not {c.asks[i][2]}'
        if r.returncode: return f'ends with {r.returncode}'
    for i in stops:
        r = start(program, str(i).encode())
        if r.returncode != 101: return f'{c.asks[i][0]}: ends with {r.returncode}, should stop with {c.asks[i][2]}'
        if code(r.stderr) != c.asks[i][2]: return f'{c.asks[i][0]}: stops with {r.stderr!r}, not {c.asks[i][2]}'
        if i in c.places and places(r.stderr) != c.places[i]: return f'{c.asks[i][0]}: stops at {", ".join(places(r.stderr))}, not at {", ".join(c.places[i])}'
def printed(program, c):
    with tempfile.TemporaryDirectory(dir='/dev/shm') as t:    # an empty folder, for programs that write files
        r = subprocess.run([program, *c.given], input=b'', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=SECONDS, cwd=t)    # both outputs, in the order they were written
    if r.stdout != c.prints: return f'prints {r.stdout!r}, not {c.prints!r}'
    if r.returncode != c.code: return f'exits with {r.returncode}, not {c.code}'


GROWS = """main := (sys: System) -> int {
    var last := ["", ""]
    for i in 0..3000000 {
        t := "number {i}"
        last = [t, "{t}{t}"]
    }
    sys.stdout.print("{last[0]}\\n")
    0
}
"""
def stopping(text, expression, code, at):
    """A case that asks one thing, which stops."""
    from suite import Case
    return Case(expression, {'main': text}, [(expression, 'panics', code)], {0: at})


def placed(compiler):
    """A wrong line, column, function or count of places has to be noticed."""
    text = 'half := (n: int) -> int { 10 / n }'
    if wrong := judge(compiler, stopping(text, 'half(0)', 'number.zero', ['1:30 in half'])): return wrong
    for at in (['1:29 in half'], ['2:30 in half'], ['1:30 in whole'], [], ['1:30 in half', '1:30 in half']):
        if not judge(compiler, stopping(text, 'half(0)', 'number.zero', at)): return f'{at} passes'


def scattered(compiler):
    """Every kind of row in the table of sites is read back: far columns, lines far below and far above, hundreds of functions, and calls that were written out."""
    from suite import Case
    lines, asks, places = [], [], {}
    def write(line): lines.append(line); return len(lines)
    def at(line, what): return f'{line}:{lines[line - 1].index(what) + 1}'
    for i in range(300):
        for _ in range(i % 45): write('')
        short = write(f'part_{i} := (n: int) -> int {{ 1 / n }}')
        name = write(f'whole_{i} := (n: int) -> int {{') and f'whole_{i}'
        call = write(f'    var a := {" " * (i * 7 % 260)}part_{i}(n - {i})')
        asked = write(f'    while 1 / (n - {i + 1000}) > 5 {{')
        for _ in range(i * 3 % 50): write('')
        write(f'        a = a + 3 / (n - {i + 3000})')
        write('    }')
        last = write(f'    a + {" " * (i * 11 % 180)}7 / (n - {i + 2000})')
        write('}')
        if i % 7: continue
        inside = f'{at(short, "/")} in part_{i}'
        for n, said in ((i, [inside, f'{at(call, f"(n - {i})")} in {name}']), (i + 1000, [f'{at(asked, "/")} in {name}']), (i + 2000, [f'{at(last, "/")} in {name}'])):
            places[len(asks)] = said; asks.append((f'{name}({n})', 'panics', 'number.zero'))
    return judge(compiler, Case('scattered', {'main': '\n'.join(lines)}, asks, places))


UNKEPT = """divide := (a: int, b: int) -> int {
    a / b
}
test "one" {
    divide(1, 0) == 1
}
"""
def tracing(compiler):
    """A test that stops names the places like any program, and itself as a test."""
    said = b'failed: main.sn "one"\npanic: division by zero [number.zero]\n  main.sn:2:7 in divide\n  main.sn:5:11 in test\n0 passed, 1 failed\n'
    def run(p): r = subprocess.run([p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=SECONDS); return None if r.stdout == said else f'says {r.stdout!r}'
    return built(compiler, {'main': UNKEPT}, run, more=['--tests'])


HUNGRY = """main := () {
    var all: List(int) = []
    while True { all.push!(1) }
}
"""
def hungry(compiler):
    """Memory that runs out says where it was asked for."""
    def run(p):
        r = subprocess.run(['prlimit', f'--as={64 << 20}', p], capture_output=True, timeout=SECONDS)
        if r.returncode != 101 or r.stderr != b'panic: there is no memory left [memory]\n  main.sn:3:27 in main\n': return f'ends with {r.returncode}: {r.stderr!r}'
    return built(compiler, {'main': HUNGRY}, run)


NAMED = """Cart := (items: List(int)) {
    total := (self) -> int { self.items.len() }
}
main := (sys: System) {
    twice := (n: int) -> int { n * 2 }
    sys.stdout.print("{Cart([twice(1)]).total()}\\n")
}
"""
def functions(program):
    """The names of the functions in the symbol table of an ELF file."""
    at, = struct.unpack_from('<Q', program, 40)
    each, count = struct.unpack_from('<HH', program, 58)
    if not at: return []
    headers = [struct.unpack_from('<IIQQQQIIQQ', program, at + i * each) for i in range(count)]
    table = next(h for h in headers if h[1] == 2)
    strings = headers[table[6]][4]
    names = []
    for i in range(1, table[5] // table[9]):
        name, _, _, _, _ = struct.unpack_from('<IBBHQ', program, table[4] + i * table[9])
        names.append(program[strings + name:program.index(b'\0', strings + name)].decode())
    return names
def symbols(compiler):
    """On request the functions have names for other programs, and nothing that is loaded changes. Without it there is nothing more."""
    plain, named = (make(compiler, {'main': NAMED}, more=more) for more in ((), ['--symbols']))
    if plain.returncode or named.returncode: return f'refused: {plain.stderr!r} {named.stderr!r}'
    plain, named = plain.stdout, named.stdout
    if functions(plain): return 'there are names that nobody asked for'
    missing = {'main.main', 'main.Cart.total', 'main.main.closure'} - set(functions(named))
    if missing: return f'no {missing} in {functions(named)}'
    size, = struct.unpack_from('<Q', plain, 96)
    same = [(0, 40), (48, 58), (64, size)]
    if size != len(plain) or any(plain[a:b] != named[a:b] for a, b in same): return 'what is loaded is not the same'


def wordings(compiler, cases):
    """What people read when a program is refused, word for word. `SNAPSHOTS=overwrite` takes what is said now, to be read in the diff."""
    path = ROOT / 'tests/suite/said.txt'; refused = [c for c in cases if c.refused]
    now = [f'=== {c.where}: {c.name}\n{make(compiler, c.files).stderr.decode().rstrip()}\n' for c in refused]
    if os.environ.get('SNAPSHOTS') == 'overwrite': path.write_text('\n'.join(now))
    # A help that changes nothing has to be noticed.
    broken = {'main': 'f := (a: int) { a = 2 }'}; said = make(compiler, broken).stderr.decode() + '  try: nothing\n    1 | ' + broken['main'] + '\n'
    if not helped(compiler, broken, LIBRARY, said): return ['said: a help that does not help is no longer noticed'], 0, len(now)
    then = [f'=== {x.rstrip()}\n' for x in path.read_text().split('=== ')[1:]]
    return [f'said: now {n}' for n in now if n not in then] + [f'said: before {t}' for t in then if t not in now], 0, len(now)


def unasked(compiler):
    """Tests cost nothing in a program: with and without them it is the same bytes."""
    program = 'Box := (n: int)\nmain := (sys: System) { sys.stdout.print("{Box(1).n}\\n") }\n'
    tests = 'test "one" {\n    xs := [Box(2)]\n    xs == [Box(2)]\n    xs[0].n < 3 and Some("a") is Some(_)\n}\n'
    got = [make(compiler, {'main': text}) for text in (program, program + tests)]
    if any(g.returncode for g in got): return got[1].stderr.decode()
    if got[0].stdout != got[1].stdout: return 'a test changes the program that is written when nobody asks for it'


def library(compiler):
    """The tests that stand in std: a program next to a library has them as its own."""
    with tempfile.TemporaryDirectory(dir='/dev/shm') as t:
        top = write({**guarded(), 'main.sn': ''.join(f'use {n.replace("/", ".")}\n' for n in STD if '/_' not in n) + 'main := () {}\n'}, Path(t))
        r = subprocess.run([Path(compiler).resolve(), 'test', top, '--library', top], capture_output=True, timeout=SECONDS)
    if r.returncode or not re.fullmatch(rb'[1-9]\d* passed, 0 failed\n', r.stdout): return f'{r.stdout.decode()}{r.stderr.decode()}'
def commands(compiler):
    """The compiler as people use it, in a folder of their own. Each line is what is typed, the code, and all that is said."""
    with tempfile.TemporaryDirectory() as t:
        def typed(line, given=b''):
            r = subprocess.run([Path(compiler).resolve(), *line.split()], cwd=t, input=given, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=SECONDS); return r.returncode, r.stdout.decode()
        for line, code, said in USED:
            if line.startswith('./'): r = subprocess.run([line], cwd=t, capture_output=True, timeout=SECONDS); got = r.returncode, r.stdout.decode()
            elif ' links ' in line: path, _, to = line.partition(' links '); (Path(t) / path).symlink_to(to); continue
            elif ' > ' in line: text, _, path = line.partition(' > '); (Path(t) / path).parent.mkdir(exist_ok=True); (Path(t) / path).write_text(text); continue
            else: got = typed(line); got = got[0], re.sub(r'\d+ bytes', 'N bytes', got[1])
            if got != (code, said): return f'{line}: ends with {got[0]} and says {got[1]!r}, not {code} and {said!r}'
        code, said = typed('--help')
        # Every command that is listed explains itself.
        for name in re.findall(r'^  (\w+) ', said.partition('Options')[0], re.M):
            code, more = typed(f'{name} --help')
            if code or f'Usage  snacc {name}' not in more: return f'{name} --help says {more!r}'
USED = [('new hello', 0, 'hello is made, start it with: snacc run hello\n'), ('new hello', 1, 'error: hello: this is there already\n'), ('run hello', 0, 'hello world\n'), ('test hello', 0, '1 passed, 0 failed\n'),
    ('build hello', 0, 'hello/hello is made, N bytes\n'), ('./hello/hello', 0, 'hello world\n'), ('build hello --out hello', 1, 'error: hello: this is a directory\n'), ('check hello', 0, ''),
    ('main := (sys: System) -> int { for a in sys.args() { sys.stdout.print(a) }, 3 } > args.sn', 0, ''), ('run args.sn a --help -o', 3, 'a--help-o'), ('build args.sn', 0, 'args is made, N bytes\n'), ('./args', 3, ''),
    ('use other\nmain := () { other.go() } > two.sn', 0, ''), ('check two.sn', 1, 'two.sn:1:1: there is no file other.sn [use.unknown]\n  1 | use other\n    | ^^^^^^^^^\n'),
    ('hidden > secret.txt', 0, ''), ('hello/link.txt links ../secret.txt', 0, ''), ('x := use "link.txt"\nmain := () { _ = x } > hello/linked.sn', 0, ''),
    ('run hello/linked.sn', 1, 'hello/linked.sn:1:10: hello/link.txt: this leads out of the directory [use.unknown]\n  1 | x := use "link.txt"\n    |          ^\n'),
    ('own := () -> int { 3 } > std/_linux.sn', 0, ''), ('use std.fs\nmain := (sys: System) { sys.stdout.print("{sys.fs.has("none")}\\n") } > trust.sn', 0, ''), ('run trust.sn', 0, 'False\n'), ('x := 1 > hello/empty.sn', 0, ''), ('run hello/empty.sn', 1, 'hello/empty.sn:1:1: a program starts at its main, and this file has none [name.unknown]\n  1 | x := 1\n    | ^\n'),
    ('run none', 1, 'error: none/main.sn: there is no such file, and a program starts there\n'), ('biuld', 2, 'error: there is no command biuld, did you mean build?\n  snacc biuld\n        ^^^^^\nsee snacc --help\n'), ('--version', 0, 'snacc 0.1.0\n')]
REACHES = """use std.io
use std.process
use std.testing
main := (sys: System) -> Result {
    out := sys.net.host("localhost", 1).connect()?
    out.write(&sys.process.program("sh")?.capture(&["-c", "ls"])?.stdout.bytes())?
    for line in io.lines(&out) { sys.stdout.print(line?) }
    _ = testing.dir([("a", "b")]).list(".")?
    Ok(())
}
"""
def waiting(compiler):
    """What a compiler holds is only checked where a program needs it. The same library by its name is checked whole, and the programs are the same."""
    for files in (sources(), {'main': REACHES}, {'main': GROWS}):
        held, named = (make(compiler, files, library=l) for l in (None, LIBRARY))
        if held.returncode or named.returncode: return f'refused: {held.stderr.decode()} {named.stderr.decode()}'
        if held.stdout != named.stdout: return 'the library that the compiler holds gives another program'
def whole(compiler):
    """What no single case shows: the compiler compiling itself with the guard, and a long program in little memory."""
    files = sources()
    def again(p):
        r = make(p, files)
        if r.returncode: return f'ends with {r.returncode}: {r.stderr.decode(errors="replace")[:300]}'
        plain.append(r.stdout)
        if plain[0] != r.stdout: return 'writes another program than without the guard'
    plain = []
    def small(p):
        r = subprocess.run(['prlimit', f'--as={64 << 20}', p], capture_output=True, timeout=SECONDS)
        if r.returncode or r.stdout != b'number 2999999\n': return f'ends with {r.returncode}: {r.stderr!r}'
    done = {'the compiler compiles itself': built(compiler, files, again), 'the compiler compiles itself with guarded memory': built(compiler, files, again, library=GUARDED), 'a long program in 64 MB': built(compiler, {'main': GROWS}, small), 'a wrong place is noticed': placed(compiler), 'every row is read back': scattered(compiler), 'a test says where': tracing(compiler), 'no memory says where': hungry(compiler), 'names on request': symbols(compiler), 'tests cost nothing': unasked(compiler), 'the tests of std': library(compiler), 'the commands': commands(compiler), 'the held library': waiting(compiler)}
    return [f'whole: {n}: {w}' for n, w in done.items() if w], len(done), len(done)
