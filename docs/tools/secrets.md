# Secrets and time

A program that branches on a secret, or looks up a place in a table with it, takes a little longer for one secret than for another. Whoever measures that often enough can learn the secret. `snacc test --secrets` finds such places.

## Write a test

`testing.secret` gives a test its secret bytes:

```test
use std.crypto.constant
use std.lists
use std.testing

right := (code: &List(u8), given: &List(u8)) -> bool {
    constant.equal_bytes(code, given).reveal()
}

test "a door code" {
    not testing.secret(4, (code) { right(code, &[1, 2, 3, 4]) })
}
```

`snacc test` runs it as any other test, with one secret, whose bytes are all 1.

## Run it

```sh
snacc test --secrets
```

builds the program as always and runs each test that calls `testing.secret` with several secrets, under [valgrind](https://valgrind.org). Each run has to go through the same instructions and read and write the same addresses. A division is refused as well, since the CPU needs longer for some numbers. Whether they are secret it cannot know, so keep a division of public numbers out of the function. The test has to pass with each secret. When `right` compares with `code == given` instead, the test fails, and says where: "a secret changes what `core.memory.alike` does, at main.sn:6".

| Option | Does |
|---|---|
| `--tries 2` | uses only so many of the secrets. At least two |
| `--record FILE` | writes down which tests were right, and does not run them again as long as the program is the same |
| `--only`, `--jobs`, `--timeout`, `--level`, `--json` | as for [other tests](testing.md) |

It needs Linux and `valgrind`, and says so and fails without them. It also fails when no test has a secret.

## Say what is public

The secrets are bytes that are all 1, all 255 and two of random ones. Where not every one is a key, name some that are:

```parts
key := testing.secret(32, (bytes) { Key.from(bytes).expect("a key").sign(&message) }, only = keys)
```

`edges` adds secrets to the usual ones. `open` names functions that may do something else for each secret, because what they get is public by then: `open = ["std.crypto.mlkem.ring.matrix"]`. What they call is open too. A name that no function has, or that never ran, is an error.

## What it does not show

- It judges this program, on this CPU, for the secrets it tried. Another compiler version or another target makes other instructions, so run it for each.
- A secret length shows, and should be no secret.
- It says nothing about power, heat or what a CPU does ahead of time.
