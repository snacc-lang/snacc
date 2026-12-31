# Risks
What each of them finds stands in [checks](../../../../docs/tools/checks/all.md).

## `risk.dropped`
```
f := () -> Result(int, str) { Err("no") }
main := () { _ = f() }
```

## `risk.error`
```
f := (r: Result(int, str)) -> Result(int, int) { r.map_err((_) { 1 }) }
```

## `risk.float`
```
f := (a: f64, b: f64) -> bool { a == b }
```

## `risk.index`
```
f := (all: &List(int), n: int) -> int { all[n] }
```

## `risk.panic`
```
f := (n: int) -> int { n > 1 => n, panic("small") }
```

## `risk.recursion`
```
f := (n: int) -> int { n < 1 => 0, f(n - 1) }
```

## `risk.system`
```
f := (sys: &System) { sys.stdout.print("a") }
main := (sys: System) { f(&sys) }
```

## `risk.todo`
```
// TODO write it
main := () { }
```

## `risk.truncate`
```
f := (n: int) -> u8 { u8.truncate(n) }
```

## `risk.exit`
