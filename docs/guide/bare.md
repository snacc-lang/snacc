# Without an operating system

A program for `x86_64-none` or `aarch64-none` is the whole of what runs: a kernel, or firmware. It is written like any other, and `main` is given the machine in place of an operating system:

```sh
snacc build --target x86_64-none --out kernel examples/bare/pc.sn
qemu-system-x86_64 -kernel kernel -display none -serial stdio -device isa-debug-exit,iobase=0xf4,iosize=4

snacc build --target aarch64-none --out kernel examples/bare/virt.sn
qemu-system-aarch64 -M virt -cpu cortex-a57 -kernel kernel -display none -serial stdio -semihosting-config enable=on,target=native
```

[examples/bare](../../examples/bare/README.md) is a shell on the serial line, with a timer and the input that interrupts.

## What `main` gets
`System` has one field, `machine`, a [`hardware.Machine`](../library/system/hardware.md). There are no files, streams, network or arguments, so asking `sys` for one is refused. A function can touch only what it is given, as everywhere.

## What you bring
A program says itself where its text goes and how it is turned off. A board module of `std` does both for a machine of QEMU:

| You want | Say |
|---|---|
| text of a panic to appear | `machine.console(say)`, once, first |
| the machine to turn off when the program ends | `machine.power(off)` |
| output | an `io.Writer` of your own, as a serial port is |
| a clock | a type of your own that is a `time.Clock` |
| more memory | a setting, below |

Both functions get the `Machine` handed to them and may capture nothing, so no hidden state is behind them. A panic goes to the console, with the calls that led there, and then turns the machine off with 101. A fault of the processor does too, such as for an address that nothing is at. A panic in the console function itself ends the program without a word. Before `console` is set its text is lost, and without `power` the processor stops.

## Memory
Lists, strings and maps work. The heap and the stack are taken when the program starts, and their sizes are settings of `package.sn`:

```parts
use std.package

build := package.Build(bare = package.Bare(stack = 64 * 1024, heap = 16 * 1024 * 1024))
```

Running out of either is a panic. The pages below the stack have nothing, so an overflow cannot reach other memory. Where the machine has less memory than the setting asks for, the heap ends with that memory on x86-64, and QEMU refuses to start the image on AArch64.

## Interrupts
An interrupt reaches the program only while it waits for one. No code is stopped in the middle, so there is nothing to lock and no function that interrupts enter. What came in is asked for:

```
use std.boards.pc
use std.hardware

// The number of the tenth tick.
ticks := (machine: &hardware.Machine) -> int {
    interrupts := pc.Interrupts.open(machine)
    _ = pc.Timer.open(machine, 100)
    interrupts.allow(0)
    mut count := 0
    while count < 10 {
        if interrupts.wait() == 0 { count += 1 }
    }
    count
}
```

- A loop that computes for long takes no interrupt until it waits.
- An interrupt only says that something is there, not how much. So ask the device until it has nothing more, and then wait, as [the example](../library/system/hardware.md#stdboardspc) does. A PC does not interrupt again for a line that stayed up.

## What of `std` works
What needs only memory and the processor works: collections, strings, text and data formats, hashes, cryptography with keys that you bring, big numbers, and `parallel`, which runs on the one processor. What asks a system is refused when a program comes to it, and the message names the module. There are no random bytes, so nothing makes a secret key.

What is not there at all: more than one processor, tasks, C libraries, `--debug` and `--guard`, and other processors such as RISC-V or the Cortex-M.

## Below the boards
The rights of [`std.hardware`](../library/system/hardware.md) reach ports and registers without `raw`. For a control register or an instruction that the language cannot say, a file that [may use `raw`](../library/system/c.md#who-may) has [`raw.emit`](../language/raw.md#instructions).

## How it is loaded
| Target | The file | Loaded by | It starts at |
|---|---|---|---|
| `x86_64-none` | ELF with a PVH note | `qemu -kernel`, Xen, cloud-hypervisor, Firecracker | 32-bit protected mode |
| `aarch64-none` | an `Image` of arm64 Linux | `qemu -kernel`, U-Boot with `booti` | EL1 or EL2 |

The x86-64 file needs the levels `v1` or `v2`. It is not a multiboot kernel, so GRUB does not start it.
