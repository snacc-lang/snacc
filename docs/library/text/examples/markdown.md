# std.markdown

Tested programs for [std.markdown](../markdown.md): blocks, the tree, addresses, and links and code of your own.

```test
use std.html
use std.markdown

shown := (part: &List(any html.Part)) -> str {
    html.print(part) is { Ok(text) => text, Err(why) => why.str() }
}
plainly := (text: &str) -> str { shown(&markdown.parse(text).html()) }

test "blocks and spans" {
    plainly("**a** ~~b~~ `c`") == "<p><strong>a</strong> <del>b</del> <code>c</code></p>\n"
    plainly("> - [x](/y \"z\")")
        == "<blockquote>\n<ul>\n<li><a href=\"/y\" title=\"z\">x</a></li>\n</ul>\n</blockquote>\n"
    plainly("3. a\n\n---") == "<ol start=\"3\">\n<li>a</li>\n</ol>\n<hr>\n"
}
test "the tree" {
    markdown.parse("a *b*") == [.Paragraph([.Text("a "), .Emphasis([.Text("b")])])]
    markdown.parse("> > a", depth = 1) == [.Quote([.Paragraph([.Text("> a")])])]
    markdown.parse("~~~rs ignore\nf()\n~~~") == [.Code(markdown.Code("rs", "ignore", "f()\n"))]
}
test "the text alone" {
    blocks := markdown.parse("![a *cat*](c.png) and\nmore")
    &blocks[0] is Paragraph(inner)
        and inner.plain() == "a cat and more"
        and inner.plain(images = False) == " and more"
}
test "addresses" {
    to := markdown.Link("/a b?q=é", None, [])
    to.href() == "/a%20b?q=%C3%A9"
    html.print(&to.element("x")) == Ok("<a href=\"/a%20b?q=%C3%A9\">x</a>")
}

external := (to: &markdown.Link, inner: List(any html.Part)) -> any html.Part {
    out := to.element(inner)
    to.address.len() > 0 and to.address[0] == '/' => out
    out.set("rel", "external")
}
numbered := (code: &markdown.Code) -> any html.Part { html.figure(code.element()) }

test "links and code of our own" {
    shown(&markdown.parse("<http://a.b>").html(link = external))
        == "<p><a href=\"http://a.b\" rel=\"external\">http://a.b</a></p>\n"
    shown(&markdown.parse("    x").html(code = numbered))
        == "<figure><pre>\n<code>x\n</code></pre></figure>\n"
    shown(&markdown.parse("<i>a</i>").html(trust = True)) == "<p><i>a</i></p>\n"
}

// A part of a page that takes one block.
Card := (block: markdown.Block) {
    pub put := (&self, to: &mut html.Writer) { self.block.put(to) }
}
test "one block in a page" {
    html.print(&Card(.Rule)) == Ok("<hr>\n")
}
```
