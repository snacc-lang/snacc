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
        if not re.search(rf'(?<![\w.]){module.split(".")[-1]}\.\w', code): yield f'uses {module} and never names it'
def prose(path, text):
    if path.suffix == '.md': text = re.sub(r'^```.*?^```|`[^`\n]*`', '', text, flags=re.S | re.M)
    elif path.suffix == '.sn': text = '\n'.join(re.findall(r'^\s*//.*$', text, re.M))
    elif path.suffix != '.py': return
    for c in sorted(set(re.findall('[\u2012-\u2015\u2190-\u21ff]', text))): yield f'holds {c!r}'


# What still names the instructions of one processor. The list only gets shorter.
TIED = {f'compiler/{p}.sn' for p in ('registers', 'registers/pairs', 'generate', *(f'generate/{f}' for f in (
    'calls', 'frame', 'inline', 'jobs', 'lines', 'loops', 'natives', 'operators', 'owners', 'patterns', 'pieces', 'rewrite', 'texts', 'values')))}
def tied(path, text):
    if path.suffix != '.sn' or path.parts[0] != 'compiler' or path.parts[1].startswith('x86') or str(path) in TIED: return
    if re.search(r'\bx86\b', re.sub(r'//.*', '', text)): yield 'names x86, which only its own folder may do'


# Each rule with a file that breaks it, so that a rule which stopped working is noticed.
RULES = {
    long: ('a.sn', '\n' * 301),
    vague: ('compiler/util.sn', ''),
    unused: ('a.sn', 'use tree\nx = 1 // tree.Span\n'),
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
    with tempfile.TemporaryDirectory() as t:
        ruined = Path(t) / 'ruined'
        subprocess.run([sys.executable, ROOT / 'search/contract.py', compiler, ruined], check=True)
        for name, judged in (('reference', None), ('compiler', compiler), ('compiler with ruined registers', ruined)):
            print(f'{name}: ', end='', flush=True)
            env = {**os.environ, 'SNACC': str(judged)} if judged else {k: v for k, v in os.environ.items() if k != 'SNACC'}
            if subprocess.run([sys.executable, ROOT / 'tests/suite.py'], env=env).returncode: sys.exit(1)


if __name__ == '__main__': main()
