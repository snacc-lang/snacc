# From C

A list knows its length, and is freed when its [one owner](../../language/references.md) is gone. `&` lends it for reading, `&mut` for changing.

```c
void twice(int *all, size_t n) {
    for (size_t i = 0; i < n; i++)
        all[i] *= 2;
}

int *all = malloc(3 * sizeof *all);
twice(all, 3);
free(all);
```
```
twice := (all: &mut List(int)) {
    for x in &mut all { x *= 2 }
}

demo := () {
    mut all := [1, 2, 3]
    twice(&mut all)
}
```

A `union` with its tag is a [type with cases](../../language/types.md). You can't read the wrong one.

```c
struct Value {
    enum { NUMBER, TEXT } kind;
    union {
        int number;
        const char *text;
    };
};
```
```
Value := Number(int) | Text(str)
```

| In C | In snacc |
|---|---|
| `NULL` | `None` |
| `#include` | [`use`](../../language/modules.md) |
| `#define`, `const` | a definition of a file, worked out while compiling |
| `<<`, `&`, `^` | `bits.shl`, `bits.and`, `bits.xor` |
| calling a library | [`std.c`](../../library/system/c.md) |
