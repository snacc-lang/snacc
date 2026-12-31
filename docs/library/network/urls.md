# std.urls

URLs and references to them, as RFC 3986 has them. What its grammar does not allow is an error, so a URL that was read is one for every other program too.

```parts
use std.urls

link := (page: &str, to: &str) -> Result(str, urls.Error) {
    Ok(urls.parse(page)?.join(&urls.parse(to)?).str())
}
```

`link("https://example.org/docs/a.html", "../b.html")` is `https://example.org/b.html`.

| Function | Gives |
|---|---|
| `urls.parse(text)` | `Result(Url, Error)`. The `Error` has `at`, the byte where it goes wrong, and a `problem` |
| `scheme()`, `host()`, `port()` | `str` and `Option(str)` in lower case, the host without escapes and brackets; `Option(int)`, only when it is written |
| `user()`, `path()`, `query()`, `fragment()` | the part as it is written, with its escapes. All but the path are an `Option(str)` |
| `segments()`, `pairs()` | `List(str)`, what stands between the slashes, and `List((str, str))`, the query as a form writes it. Both without escapes |
| `str()` | the URL as it was written |
| `join(&reference)` | the `Url` that a link means on this page |
| `normal()` | the `Url` in the one way to write it, for comparing: small letters, no escape that is not needed, no `.` or `..` |
| `with_segments(&parts)`, `with_pairs(&pairs)` | the `Url` with another path or query. The parts are escaped, so they can come from outside. A part that is `.` or `..` gives `None` |
| `without_user()` | the `Url` without name and password, for a log |
| `urls.escape(text)`, `urls.unescape(text)` | `str` that can stand anywhere in a URL; `Option(str)`, `None` when a `%` has no two hex digits |

A segment can hold a `/` or be `..` once its escapes are gone, so `segments()` is no path for a file. A host outside of ASCII is written in its `xn--` form, which this does not make; escapes in a host have to give UTF-8.

## Example

```test
use std.urls

test "the parts of a URL" {
    one := urls.parse("https://me@example.org:8443/a%20b/c?q=x+y#top")?
    one.scheme() == "https" and one.user() == Some("me")
    one.host() == Some("example.org") and one.port() == Some(8443)
    one.path() == "/a%20b/c" and one.segments() == ["a b", "c"]
    one.query() == Some("q=x+y") and one.pairs() == [("q", "x y")]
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
    one.normal() == urls.parse("http://example.org/~b")?
}
test "what is wrong" {
    urls.parse("http://a b") is Err(error)
        and error.str() == "8: the byte 20 has to be escaped"
    urls.escape("a/b") == "a%2Fb" and urls.unescape("a%2Fb") == Some("a/b")
}
```
