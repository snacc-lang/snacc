# Principles

When two designs are both possible, these decide.

1. **One idea, one form.** If two spellings would mean the same thing, one of them is an error, and the error shows the other. An abbreviation is fine: `n += 1`, or a type that is left out where it is known.
2. **One symbol, one meaning.** `:` brings a new name and `=` gives a value, everywhere: in a file, in a block, in a call.
3. **Effects are marked.** Changing a variable, leaving a function early, failing and copying a list each have a sign of their own, so you find them when you read a change.
4. **Nothing is privileged.** `bool`, `Option`, `+` and most of `str` are definitions in the library. You can read them, and your types can do the same.
5. **Common things are short, rare things are clear.** What is common was counted in real programs.
6. **A wrong program panics.** It never carries on with a wrong answer.

A form that needs an exception to be explained is probably the wrong form. These are defaults with reasons though, and no laws. When a real program shows one of them hurting, the program wins.
