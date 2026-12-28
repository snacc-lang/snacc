"""Everything that has to hold before a change lands: `python3 tests/gate.py`. The rules are in docs/conventions.md."""
import os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
LINES = {'.sn': 300, '.md': 160, '.py': 400}
VAGUE = {'util', 'utils', 'common', 'misc', 'helper', 'helpers', 'manager', 'shared'}


def long(path, text):
    most = 40 if path.name == 'HANDOFF.md' else LINES.get(path.suffix)
    n = text.count('\n')
    if most and n > most: yield f'has {n} lines, at most {most}'
def vague(path, text):
    for part in path.with_suffix('').parts:
        if part.lower() in VAGUE: yield f'{part} says nothing about what is in it'
def unused(path, text):
    if path.suffix != '.sn': return
    code = re.sub(r'//.*', '', re.sub(r'^use .*$', '', text, flags=re.M))
    for module in re.findall(r'^use ([\w.]+)$', text, re.M):
        # What it gives to types is used without its name.
        home = next((p for top in (ROOT / path.parts[0], ROOT) if (p := top / (module.replace('.', '/') + '.sn')).exists()), None)
        if home and re.search(r'^(?:\w+\.)*[A-Z]\w*(?:\(.*?\))? \{', home.read_text(), re.M): continue
        if not re.search(rf'(?<![\w.]){module.split(".")[-1]}\.\w', code): yield f'uses {module} and never names it'
def prose(path, text):
    if path.suffix == '.md': text = re.sub(r'^```.*?^```|`[^`\n]*`', '', text, flags=re.S | re.M)
    elif path.suffix == '.sn': text = '\n'.join(re.findall(r'^\s*//.*$', text, re.M))
    elif path.suffix != '.py': return
    for c in sorted(set(re.findall('[\u2012-\u2015\u2190-\u21ff]', text))): yield f'holds {c!r}'


# Names, as `Names` in the conventions has them.
SHORT = {'arg', 'args', 'arr', 'attr', 'buf', 'cfg', 'cnt', 'ctx', 'cur', 'decl', 'decls', 'def', 'defs', 'dir', 'dst', 'elem', 'env', 'err', 'expr', 'exprs', 'fn', 'fun', 'func', 'idx', 'impl', 'init', 'int', 'len', 'msg', 'num', 'obj', 'op', 'ops', 'param', 'params', 'pos', 'prev', 'ptr', 'ref', 'refs', 'src', 'stmt', 'str', 'tmp', 'unref', 'val', 'vals', 'vars'}
SPELLED = {'Int', 'Err', 'int'}     # The type and its conversion, and the alternative.
DEFINED = re.compile(r'^ *([a-z_]\w*!?)(?:\(.*?\))? = \(.*?\) *(?:-> (.*?) )?\{', re.M)
def code(text):
    """The text without its comments and what stands in quotes."""
    return re.sub(r"'(?:\\.|[^'\\\n])[^'\n]{0,3}'", "' '", re.sub(r'"(?:\\.|[^"\\\n])*"', '""', re.sub(r'//.*', '', text)))
def short(path, text):
    if path.suffix != '.sn' or path.name == 'learned.sn': return
    for name in sorted(set(re.findall(r'(?<!\w)[A-Za-z_]\w*', code(text))) - SPELLED):
        for word in re.findall('[A-Z]?[a-z]+', name):
            if word.lower() in SHORT and word not in SPELLED: yield f'{name}: {word.lower()} is not a word, spell it out'
def told(path, text):
    if path.suffix != '.sn': return
    for name, gives in DEFINED.findall(text):
        if re.match('_*(to|as|try|check)_', name) or re.search('_or_(fail|stop|none)!?$', name): yield f'{name} says what its type says already'
        if re.match('_*(is|has|can)_', name) and gives != 'Bool': yield f'{name} reads as a question, but gives {gives or "nothing"}'
# What the library calls each act, and what others call it.
ACTS = {'new': 'create make init', 'size': 'length len count', 'get': 'find lookup fetch', 'set!': 'insert! put! assign!', 'push!': 'append! add!', 'remove!': 'delete! erase! discard!',
        'has': 'contains includes exists', 'read': 'parse load decode', 'write': 'encode serialize', 'text': 'string show format'}
def alike(path, text):
    if path.suffix != '.sn' or not re.match(r'compiler/(?:std/|core[./])', path.as_posix()): return
    for name, _ in DEFINED.findall(text):
        for act, others in ACTS.items():
            if name in others.split(): yield f'{name} is called {act} everywhere else'
        if not name.startswith('_') and name.count('_') > 1: yield f'{name} has more than two words'


# What newcomers write and get told about.
NEWCOMERS = (ROOT / 'tests/suite/newcomers.test').read_text()
def unheard(path, text):
    if path.name != 'habits.sn': return
    for word in re.findall(r'_Habit\("(\w+)"', text):
        if f'=== {word}\n' not in NEWCOMERS: yield f'{word} has no case in newcomers.test'


# Where another machine is put in the place of this one.
CHOICE = 'compiler/target.sn'
def tied(path, text):
    if path.suffix != '.sn' or path.parts[0] != 'compiler' or path.parts[1].startswith('x86') or str(path) == CHOICE: return
    if re.search(r'\bx86\b', re.sub(r'//.*|"[^"\n]*"', '', text)): yield 'names x86, which only its own folder may do'


# The compiler holds the library as text, file by file.
def held(path, text):
    if path.as_posix() != 'compiler/library.sn': return
    for p in sorted([*(ROOT / 'compiler/core').glob('*.sn'), *(ROOT / 'compiler/std').rglob('*.sn')]):
        name = p.relative_to(ROOT / 'compiler').as_posix()
        if f'use "{name}"' not in text: yield f'does not hold {name}'


# Each rule with a file that breaks it, so that a rule which stopped working is noticed.
RULES = {
    long: ('a.sn', '\n' * 301),
    vague: ('compiler/util.sn', ''),
    unused: ('a.sn', 'use tree\nx = 1 // tree.Span\n'),
    short: ('a.sn', 'f = (decl: Int) { }\n'),
    told: ('a.sn', 'to_text = (n: Int) -> Text { "" }\n'),
    alike: ('compiler/std/map.sn', 'Map = (n: Int) {\n    length = (&self) -> Int { 0 }\n}\n'),
    unheard: ('compiler/parser/habits.sn', '_Habit("unless", "it is not", "")'),
    held: ('compiler/library.sn', 'std = 1\n'),
    tied: ('compiler/check/a.sn', 'use x86\n'),
    prose: ('a.md', 'one \u2014 two\n'),
}


def files():
    for top in ('bench', 'compiler', 'docs', 'reference', 'search', 'tests'):
        for p in sorted((ROOT / top).rglob('*')):
            if p.suffix in LINES: yield p.relative_to(ROOT), p.read_text()


def main():
    bad = [f'the rule {rule.__name__} no longer notices what breaks it' for rule, (path, text) in RULES.items() if not list(rule(Path(path), text))]
    bad += [f'{path}: {what}' for path, text in files() for rule in RULES for what in rule(path, text)]
    for b in bad: print(b)
    if bad: sys.exit(1)
    compiler = ROOT / 'bin/snacc'
    # What the introduction shows is run as well.
    if subprocess.run([sys.executable, ROOT / 'brand/site/check.py', compiler]).returncode: sys.exit(1)
    with tempfile.TemporaryDirectory() as t:
        ruined = Path(t) / 'ruined'
        subprocess.run([sys.executable, ROOT / 'search/contract.py', compiler, ruined], check=True)
        for name, judged in (('reference', None), ('compiler', compiler), ('compiler with ruined registers', ruined)):
            print(f'{name}: ', end='', flush=True)
            env = {**os.environ, 'SNACC': str(judged)} if judged else {k: v for k, v in os.environ.items() if k != 'SNACC'}
            if subprocess.run([sys.executable, ROOT / 'tests/suite.py'], env=env).returncode: sys.exit(1)


if __name__ == '__main__': main()
