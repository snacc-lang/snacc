"""What reading gives: a tree of nodes, or a refusal with its place."""
from dataclasses import dataclass, field


class Refused(Exception):
    """The program is not snacc. Carries a stable code, a sentence and a place."""
    def __init__(self, code, text, at): super().__init__(f'{at[0]}:{at[1]}: {text} [{code}]'); self.code, self.text, self.at = code, text, at


@dataclass
class Node:
    kind: str
    at: tuple
    parts: dict = field(default_factory=dict)
    def __getattr__(self, name):
        try: return self.__dict__['parts'][name]
        except KeyError: raise AttributeError(name) from None
