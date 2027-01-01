# std.urls

Parse, join and build URLs as RFC 3986 has them. Anything its grammar does not allow is an error, so a URL you could read is valid for other programs too.

```parts
use std.urls

link := (page: &str, to: &str) -> Result(str, urls.Error) {
    Ok(urls.parse(page)?.join(&urls.parse(to)?).str())
}
```

`link("https://example.org/docs/a.html", "../b.html")` is `https://example.org/b.html`.

## Reading

| Function | Returns |
|---|---|
| `urls.parse(text)` | `Result(Url, Error)`. The `Error` has `at`, the byte where it goes wrong, and a `problem` |
| `scheme()`, `host()`, `port()` | `str`, `Option(str)`, `Option(int)` |
| `user()`, `path()`, `query()`, `fragment()` | the part as written, with its escapes. All but the path are an `Option(str)` |
| `segments()` | `List(str)`, the parts between the slashes, unescaped |
| `pairs()` | `List((str, str))`, the query as a form writes it, unescaped |
| `param(name)` | `Option(str)`, the first value of this name among the pairs |
| `str()` | the URL as it was written |

- `scheme()` and `host()` are in lower case, and the host has no escapes or brackets. `port()` is only there when written.
- **A segment can contain `/` or be `..` once unescaped, so do not use `segments()` as a file path.**
- A host outside ASCII has to be in its `xn--` form, which this does not make. Escapes in a host have to give UTF-8.

## Building

| Function | Returns |
|---|---|
| `join(&reference)` | the `Url` that a link on this page means |
| `normalized()` | the `Url` in one canonical form, for comparing: lower case, no needless escapes, no `.` or `..` |
| `with_segments(&parts)`, `with_pairs(&pairs)` | the `Url` with another path or query |
| `without_user()` | the `Url` without name and password, for a log |
| `urls.escape(text)` | `str` that can go anywhere in a URL |
| `urls.unescape(text)` | `Option(str)`, `None` when a `%` has no two hex digits |

`with_segments` and `with_pairs` escape the parts, so they can come from outside. A part that is `.` or `..` gives `None`.

## Example

```test
use std.urls

test "the parts of a URL" {
    one := urls.parse("https://me@example.org:8443/a%20b/c?q=x+y#top")?
    one.scheme() == "https" and one.user() == Some("me")
    one.host() == Some("example.org") and one.port() == Some(8443)
    one.path() == "/a%20b/c" and one.segments() == ["a b", "c"]
    one.query() == Some("q=x+y") and one.pairs() == [("q", "x y")]
    one.param("q") == Some("x y") and one.param("p") == None
    one.fragment() == Some("top")
    one.without_user().str() == "https://example.org:8443/a%20b/c?q=x+y#top"
}
test "a link on a page" {
    page := urls.parse("https://example.org/docs/a.html")?
    page.join(&urls.parse("../b.html?x")?).str() == "https://example.org/b.html?x"
}
test "an address from what somebody typed" {
    base := urls.parse("https://example.org")?
    base.with_segments(&["files", "a/b"])?.with_pairs(&[("q", "1 & 2")]).str()
        == "https://example.org/files/a%2Fb?q=1%20%26%202"
    base.with_segments(&[".."]) == None
}
test "two that are the same" {
    one := urls.parse("HTTP://Example.org/a/../%7eb")?
    one.normalized() == urls.parse("http://example.org/~b")?
}
test "what is wrong" {
    urls.parse("http://a b") is Err(error)
        and error.str() == "8: the byte 20 has to be escaped"
    urls.escape("a/b") == "a%2Fb" and urls.unescape("a%2Fb") == Some("a/b")
}
```
