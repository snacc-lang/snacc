# Documentation
`snacc doc NAME` shows a module, a type or a function, and `snacc doc --html DIR` makes a website of them.

The comment right above a definition is its documentation, for `snacc doc`, its website and the editor. Definitions of one line that follow each other without an empty line share the one above the first, when all of them are `pub` or none is. A longer definition, or one that needs other words, has its own.

```
// The sides of the box, in meters.
pub width := 2
pub height := 3

// What the box holds.
pub volume := () -> int { width * height * depth }
depth := 4
```

A listing says a shared comment once, above those that share it. A method whose block asks more of the types than the type does has `// for List(T: Ord)` with it. `snacc check --set docs.missing=warn` finds what has no comment, by the same rule.
