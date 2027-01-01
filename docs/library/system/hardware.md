# The machine

For programs that run [without an operating system](../../guide/bare.md): `main` gets `sys.machine`, and every other right comes from it. These are the modules behind it. Only a program for `x86_64-none` or `aarch64-none` can run what is on this page, so the examples here are checked by the compiler, and what they call is run in QEMU by the suite.

## `std.hardware`
`hardware.Machine` has three rights, and says where text goes and how the machine is turned off.

| Right | Reaches |
|---|---|
| `ports` | the I/O ports of x86-64. `only` gives fewer of them |
| `devices` | registers at addresses of memory, and memory that a device uses by itself. `at` refuses the memory of the program |
| `cpu` | waiting for interrupts, the time, the firmware, the debugger |

**Each of them is the whole machine.** A device that copies memory by itself can be told to write anywhere, and so can a debugger by `semihost`. So give such a right only to code that you trust with all of the memory.

```test
use std.hardware

// A port of the 16550 kind at 0x3F8, and a PL011 at 0x09000000.
say := (machine: &hardware.Machine, bytes: &List(u8)) {
    com := machine.ports.only(0x3F8, 8)
    for b in bytes { com.write(0x3F8, b) }
}
// QEMU's exit device.
off := (machine: &hardware.Machine, code: int) {
    machine.ports.write32(0xF4, u32.truncate(code))
}
start := (machine: &hardware.Machine) {
    machine.console(say)
    machine.power(off)
    // What the loader left about the machine.
    _ = machine.boot()
}
ports := (machine: &hardware.Machine) -> int {
    chip := machine.ports.only(0x70, 2)
    chip.write16(0x70, 1)
    chip.write32(0x70, 1)
    int(chip.read(0x71)) + int(chip.read16(0x70)) + int(chip.read32(0x70))
}
registers := (machine: &hardware.Machine) -> int {
    region := machine.devices.at(0x0900_0000, 0x1000).only(0, 64)
    region.write(0, 1)
    region.write16(2, 1)
    region.write32(4, 1)
    region.write64(8, 1)
    // A queue that the device reads and writes, and where it finds that.
    queue := machine.devices.dma(4096)
    region.write64(16, queue.address())
    int(region.read(0)) + int(region.read16(2)) + int(region.read32(4)) + region.read64(8)
}
time := (machine: &hardware.Machine) -> Never {
    before := machine.cpu.ticks()
    _ = machine.cpu.frequency()
    machine.cpu.alarm(1000)
    // The number of the interrupt on x86-64, and `None` on AArch64.
    _ = machine.cpu.wait()
    _ = machine.cpu.firmware(0x8400_0000)
    _ = machine.cpu.semihost(0x11, &[before])
    machine.cpu.halt()
}
test "the functions above are what a program calls" { True }
```

- A register is read and written at a multiple of its size. Anything else is a panic, on every processor.
- Each access happens where it is written and in that order, also between registers and memory of `dma`. So a device that is told of a queue finds all that was written into it before.
- **A list is no memory for a device**: the program sees its memory at other addresses than the device does. `dma` has an `address` for both. It is never given back, so ask once and use it again.
- On x86-64 the first 4 GB can be reached. On AArch64 it is 2 GB: the first for registers, the second as memory, as on QEMU's `virt`. A board whose devices stand above that needs page tables of its own, from a file with `raw`.

## `std.boards.pc`
The PC that `qemu-system-x86_64` makes: its serial port, which is an `io.Writer`, its two interrupt controllers, its timer and its keyboard controller. `start` makes the port the console and says how the machine is turned off, with QEMU's `-device isa-debug-exit,iobase=0xf4,iosize=4` or its power management.

```test
use std.boards.pc
use std.hardware

echo := (machine: &hardware.Machine) -> Never {
    serial := pc.start(machine)
    again := pc.Serial.open(machine)
    again.print("type")
    interrupts := pc.Interrupts.open(machine)
    serial.listen()
    // Line 4 is the serial port, 1 the keyboard and 0 the timer.
    interrupts.allow(4)
    interrupts.allow(1)
    keys := pc.Keyboard.open(machine)
    _ = pc.Timer.open(machine, 100)
    while {
        // All that is there, and only then wait: a line that stays up does not interrupt again.
        if serial.received() is Some(byte) { _ = serial.write(&[byte]), continue }
        if keys.code() is Some(code) { serial.print("key {code}"), continue }
        _ = interrupts.wait()
    }
}
test "the functions above are what a program calls" { True }
```

## `std.boards.virt`
The `virt` machine of `qemu-system-aarch64` with version 2 of its interrupt controller: a PL011 serial port, the controller and the generic timer. It turns off by PSCI, and with a code other than 0 by semihosting, so start QEMU with `-semihosting-config enable=on,target=native`.

```test
use std.boards.virt
use std.hardware

echo := (machine: &hardware.Machine) -> Never {
    serial := virt.start(machine)
    again := virt.Serial.open(machine)
    again.print("type")
    interrupts := virt.Interrupts.open(machine)
    serial.listen()
    // Line 33 is the serial port, 27 the timer.
    interrupts.allow(33)
    interrupts.allow(27)
    mut timer := virt.Timer.open(machine, 100)
    while {
        if serial.received() is Some(byte) { _ = serial.write(&[byte]), continue }
        if interrupts.wait() == 27 { timer.next() }
    }
}
test "the functions above are what a program calls" { True }
```

Another board is a module of your own, written with the rights of `std.hardware`.
