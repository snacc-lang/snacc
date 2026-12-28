"""Families of cases that are too many to write. Each works out its answers here, without asking the compiler."""
from families.arithmetic import arithmetic, expressions, precedence
from families.characters import characters
from families.choices import choices
from families.integers import bitwise, conversions, memory, mixing, operators
from families.leaving import leaving
from families.lending import lending, moving
from families.owners import owners
from families.wild import programs

# Pieces of about the same size, so they can be made and judged side by side.
PIECES = [(f, ()) for f in (arithmetic, expressions, precedence, characters, choices, leaving, lending, moving, operators, conversions, mixing, bitwise, memory)] + [(programs, (range(i, 1500, 50),)) for i in range(50)] + [(owners, (range(i, 600, 20),)) for i in range(20)]
