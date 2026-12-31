# Errors

There are two kinds of wrong, and they have nothing in common.

A **panic** is a mistake in the program: an index outside of a list, an overflow, a `Some` that had to be there. It ends the program and says where. An **error** happens to a program that is right: the file is missing, the other side hung up. It's a value, and you handle it or pass it on.

```
load := (text: str) -> Result(int) {
    n := int.parse(text).ok_or("`{text}` is not a number").context("read the port")?
    Ok(n)
}
```

## `?` does one thing
`f()?` takes the value, or returns the error. It converts nothing and records nothing. It's by far the most common control flow in Rust programs we counted, so it has to be short, and because it is in the line you can see every place where a function can end early. That is what exceptions don't give you.

A step that should say more says it: `.context("read the port")` puts a line in front of the error. The message for people is then the way from what was wanted to what went wrong.

## Libraries name their errors, programs report them
A library gives an enum, `Result(T, ParseError)`, so you can match every case and the compiler says when you forgot one. A program often only prints what went wrong. For that `Result(T)` is enough, and its error is `any Error`, which every value with a `str` fits.

A `Result` that nobody looks at does not compile. `_ = f()` drops one on purpose.

## A panic can't be caught
If it could, a library would have to think about what state everything is in after one, and people would use it for errors. So a panic ends the program, with the calls that led there. A server that has to survive its own mistakes runs its work in a second process.

An overflow panics as well, in every build. A sum that is silently wrong is worse than a program that stops. Where wrapping is what you want, `+%` says so.
