# Design

Why snacc is as it is, for who is curious. You need none of this to use it.

- [principles](principles.md): what decides when two designs are both possible
- [ownership](ownership.md): memory without a garbage collector, and without lifetimes in signatures
- [isolation](isolation.md): why only `main` gets the outside world, and what that says about threads
- [errors](errors.md): values for what can go wrong, a panic for what must not
- [marks](marks.md): `mut`, `!`, `&mut` and `?`, and why a reader sees them
- [compile time](compile-time.md): ordinary code behind an `@`, and no macros
- [visibility](visibility.md): private by default, and `pub` with names
- [packages](packages.md): no build scripts, no registry, no lock file
- [where it comes from](influences.md): what we took from other languages

The language still changes, and so can everything here. If a real program shows that one of these hurts, tell us.
