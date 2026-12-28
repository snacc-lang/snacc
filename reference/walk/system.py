"""The outside of a program: where it writes and reads."""
import time

from .values import UNIT, Group


class Output:
    def __init__(self, write): self.send = write
    def do(self, name, v): self.send(v if name == 'print' else bytes(v)); return UNIT
class Input:
    def __init__(self, read): self.read = read
class System(Group):
    """What main is given, with what follows the name of the program."""
    def __init__(self, out, error, read, given=()): super().__init__(('out', 'error', 'input'), [Output(out), Output(error), Input(read)]); self.given = given
    def do(self, name): return list(self.given) if name == 'arguments' else time.monotonic_ns()
