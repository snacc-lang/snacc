"""The outside of a program: where it writes and reads."""
from .values import UNIT, Group


class Output:
    def __init__(self, write): self.send = write
    def do(self, name, v): self.send(v if name == 'print' else bytes(v)); return UNIT
class Input:
    def __init__(self, read): self.read = read
def system(out, error, read): return Group(('out', 'error', 'input'), [Output(out), Output(error), Input(read)])
