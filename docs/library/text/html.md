# std.html

`std.html` makes pages out of values. An element is a function, and what stands in it is its first argument: a text, a number, an element, a list or an `Option` of these. The items of a list can differ.

```
use std.html
use std.lists

Post := (title: str, tags: List(str), note: Option(str))

card := (post: &Post) -> html.Element {
    html.article([
        html.h2(post.title.copy())
        html.ul(post.tags.map((tag) { html.li(tag.copy()) }))
        post.note.map((note) { html.p(["Note: ", html.em(note.copy())]) })
    ]).class("card")
}
page := (posts: &List(Post)) -> html.Element {
    html.html([
        html.head([html.charset(), html.title("Posts"), html.link("stylesheet", href = "/site.css")])
        html.body(html.main(posts.map(card)))
    ])
}
main := (sys: System) -> Result((), html.Error) {
    posts := [Post("Hello", ["a", "b"], None)]
    sys.stdout.print(html.print(&page(&posts))?)
    Ok(())
}
```

What an element needs is a parameter of its function: `html.img("cat.webp", alt = "a cat")`. Everything else is a method. `.class("a b")` adds to the classes, `.id("top")` sets the id, `.set("title", "x")` any attribute, `.srcdoc(html.Trusted(page))` the document of an `iframe`, `.flag("hidden", is_old)` one without a value, and `.maybe("lang", found)` one that may be missing. `html.element("svg", inner)` makes one that has no function here. Names of elements and attributes are written in small letters, which a browser reads the same in SVG.

A component is a function that gives an `html.Element`. A type of yours can stand in a page when it is an `html.Part`:

```
use std.html

User := (name: str) {
    put := (&self, to: &mut html.Writer) { html.b(self.name.copy()).class("user").put(to) }
}
greeting := (user: User) -> html.Element { html.p(["Hello ", user]) }
```

## What is refused
`html.print` escapes text for where it stands. In `script`, `style`, `iframe`, `noembed`, `noframes` and `xmp` it is written as it is, so what a user wrote never belongs there. A mistake is an `html.Error`, with the path to it. A page that is a constant is printed while compiling, so there it is a mistake of the program.

For markup that is put together by hand, `html.escape(&text)` writes `&`, `<`, `>` and both quotes out, which is enough for text and for a value in quotes.

| Page | Error |
|---|---|
| `html.a("x", href = "javascript:f()")` | ``a: `javascript:f()` has a scheme that is not allowed`` |
| `html.p(html.div("x"))` | ``p: a browser moves `<div>` out of `<p>` `` |
| `html.title(html.b("x"))` | ``title: a browser reads `<b>` in `<title>` as text`` |
| `html.element("br", "x")` | ``br: `<br>` holds nothing`` |
| `.set("srcdoc", "x")` | ``iframe: `srcdoc` is markup: give it with `.srcdoc(html.Trusted(...))` `` |
| two elements with `.id("top")` | ``div > p: the id `top` is there twice`` |
| `html.a("x", href = "#gone")` in an `html.html` | ``html > body > a: `#gone` is on no element`` |
| `.set("onclick", "f()")` | ``div: `onclick` cannot be a name here`` |
| `html.style("</style>")` | ``style: the text would end `<style>` `` |

An address has one of the schemes `http`, `https`, `mailto`, `tel`, `sms`, `ftp` and `blob`, none, or is an image as `data:`. Of the places where a browser moves an element, these are refused: a block in a `p`, a link, button or form in its own kind, `li`, `dt`, `dd` and headings in their own kind, and what is in or outside the parts of a table. There are others.

`html.Trusted("<b>x</b>")` is written as it is. It is meant for markup that a program made, never for what a user wrote.
