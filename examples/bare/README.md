# A shell on a bare machine

A kernel that boots on a machine with nothing else on it, says what it is on the serial line, and answers what is typed: `help`, `add 2 3`, `sha TEXT`, `set`, `get`, `up` and `halt N`, which turns the machine off with that code. A timer and the serial port interrupt it.

| File | Has |
|---|---|
| [shell.sn](shell.sn) | the shell, which is the same everywhere, and what it asks of a machine |
| [pc.sn](pc.sn) | `main` for `x86_64-none` |
| [virt.sn](virt.sn) | `main` for `aarch64-none` |

```sh
snacc build --target x86_64-none --out kernel examples/bare/pc.sn
qemu-system-x86_64 -kernel kernel -display none -serial stdio -device isa-debug-exit,iobase=0xf4,iosize=4

snacc build --target aarch64-none --out kernel examples/bare/virt.sn
qemu-system-aarch64 -M virt -cpu cortex-a57 -kernel kernel -display none -serial stdio -semihosting-config enable=on,target=native

snacc test examples/bare/shell.sn        # what the shell answers, on your own machine
```

What such a program has and lacks: [without an operating system](../../docs/guide/bare.md).
