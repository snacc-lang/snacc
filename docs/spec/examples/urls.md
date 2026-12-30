# std.urls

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
