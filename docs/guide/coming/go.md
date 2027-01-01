# From Go

`?` hands the error to the caller. An error that nobody looks at does not compile.

```go
func double(text string) (int, error) {
	n, err := strconv.Atoi(text)
	if err != nil {
		return 0, err
	}
	return 2 * n, nil
}
```
```
double := (text: str) -> Result(int) {
    n := int.parse(text).ok_or("no number")?
    Ok(2 * n)
}
```

Work on many things at once is a loop over what is done. It ends when all of it has.

```go
var all sync.WaitGroup
for _, item := range items {
	all.Add(1)
	go func() {
		defer all.Done()
		work(item)
	}()
}
all.Wait()
```
```parts
for done in sys.tasks.over(&items, 8, work) { }
```

| In Go | In snacc |
|---|---|
| `nil` | `None`, of an `Option` |
| channels | [`tasks.Queue`](../../library/concurrency/tasks.md#tasksqueue) |
| `defer file.Close()` | nothing. A value is closed at the end of its block |
| a capital letter | `pub` |
| `go.mod` | [`package.sn`](../../tools/packages.md) |
