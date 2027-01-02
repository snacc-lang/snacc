# WebAssembly

`--target wasm32-wasi` makes a module that any runtime with [WASI](https://wasi.dev) preview 1 runs.

```sh
snacc build --target wasm32-wasi --out hello.wasm hello.sn
wasmtime run hello.wasm
```

A panic prints its message and place, as everywhere, and the module ends with 101. With `--debug` the module also has the names of its functions, which the backtraces of the runtime show.

## What a program has

| Of `System` | In a module |
|---|---|
| `args`, `env`, `stdin`, `stdout`, `stderr`, `clock`, `random` | works |
| `tasks` | works, on one thread: a group runs its tasks when somebody waits for it |
| `fs` | below the directories that the runtime gives |
| `net`, `process`, `signals`, locks, permissions, watching files, terminals | `io.Unsupported` |

A module sees no file until the runtime gives it a directory. Its working directory is `/`, which is the one given as `.`. Without `--dir`, opening any path fails with `path escapes the directory`:

```sh
wasmtime run --dir . --env WHO=you hello.wasm first second
```

## Tests

`snacc build --tests --target wasm32-wasi` makes a module that runs the tests. A module cannot start a process for each, so the first test that fails ends the run with its panic, and [`testing.panics`](../library/testing.md#panics) is not there.

With `--verify` the compiler reads the module that it made as an engine would, and stops with the function, the byte and the instruction whose operands do not fit. That is a fault of the compiler, which you would else see when you run the module.

## In node

```js
import { readFile } from 'node:fs/promises'
import { WASI } from 'node:wasi'

const wasi = new WASI({ version: 'preview1', args: ['hello'], env: process.env, preopens: { '.': '.' } })
const module = await WebAssembly.compile(await readFile('hello.wasm'))
const instance = await WebAssembly.instantiate(module, wasi.getImportObject())
process.exitCode = wasi.start(instance)
```

A browser needs the same imports from a script, which is not part of snacc.

## Limits

- A module cannot load libraries of C. A program that calls one is refused, and so is one that
  hands C a function, calls by an address or uses `raw.entered`.
- The stack of a program is at most 64 MiB, and a larger `stack` setting is cut to that. The runtime has a stack of its own, which usually runs out first with a deep recursion and ends the module without the message of snacc: `wasmtime run -W max-wasm-stack=67108864` gives it more, and `--set stack=1M` makes the program stop itself earlier.
- The module needs 128-bit SIMD and bulk memory, which all current runtimes have.
