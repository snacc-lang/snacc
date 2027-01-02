# Everyday things

## Ask a question
`std.terminal.ask` asks the person at the terminal, and takes a command line option that answers for them when there is none. All its questions are in [ask](../library/terminal/ask.md).

```parts
use std.terminal.ask

name := (sys: &System) -> Result(str, ask.Error) {
    ask.input(&sys.stdin, &sys.stderr, "Name?", "--name")
}
```

## Format a number
```test
test "places and units" {
    share := 2.0 / 3.0
    share.fixed(2) == "0.67"
    "{7} apples" == "7 apples"
}
```

For sizes, durations and large counts there is [`std.layout`](../library/terminal/layout.md).

## Sort
`sorted_on` gives a sorted copy, ordered by what the function returns. A minus sign turns a number around.

```test
use std.sort

test "largest first" {
    [2, 9, 4].sorted_on((n) { -n }) == [9, 4, 2]
    ["b", "a"].sorted_on((word) { word.copy() }) == ["a", "b"]
}
```

## Random numbers
A `random.Rng` with a seed gives the same numbers each time. Take the seed from `sys.random` when they should differ.

```test
use std.random

test "a die" {
    mut rng := random.Rng.new(7)
    roll := rng.range(1, 7)
    roll >= 1 and roll < 7
}
```

For keys and other secrets use [`std.crypto`](../library/crypto/keys.md), not `Rng`.

## Sleep and stop
```parts
use std.time

later := (sys: System) {
    _ = sys.clock.sleep(2 * time.second)
    exit(2)
}
```

`exit` ends the program with that code at once. A `main` that returns an `Err` ends with code 1.
