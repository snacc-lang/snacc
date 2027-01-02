# std.html

`std.html` builds HTML pages out of values, and escapes text for you. Each element is a function. Its first argument is the content: a string, a number, an element, or a list or `Option` of these. The items of a list can differ.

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

## Attributes

Attributes that an element requires are parameters of its function: `html.img("cat.webp", alt = "a cat")`. Everything else is a method:

| Method | Does |
|---|---|
| `.class("a b")` | adds classes |
| `.id("top")` | sets the id |
| `.set("title", "x")` | sets any attribute |
| `.flag("hidden", is_old)` | sets an attribute without a value |
| `.maybe("lang", found)` | sets an attribute if there is a value |
| `.srcdoc(html.Trusted(page))` | sets the document of an `iframe` |

`html.element("svg", inner)` makes an element that has no function of its own. Element and attribute names are written in lowercase, which a browser reads the same in SVG.

## Components

A component is a function that returns an `html.Element`. Your own type can go into a page when it is an `html.Part`:

```
use std.html

User := (name: str) {
    put := (&self, to: &mut html.Writer) { html.b(self.name.copy()).class("user").put(to) }
}
greeting := (user: User) -> html.Element { html.p(["Hello ", user]) }
```

## Escaping

`html.print` escapes text according to where it is. **In `script`, `style`, `iframe`, `noembed`, `noframes` and `xmp` text is written as it is, so never put user input there.**

Inside `svg` and `math` a browser reads by other rules: there text is escaped in every element, and an element of HTML that would end the drawing, like `div`, is refused.

`html.Trusted("<b>x</b>")` is written as it is too. Use it for markup that your program made, never for what a user wrote.

For markup that you put together by hand, `html.escape(&text)` escapes `&`, `<`, `>` and both quotes. That is enough for text and for a quoted attribute value.

`html.unescape(&text)` is the way back, for text that was read from a page: `&amp;`, `&#x26;` and every other name of HTML, by the rules a browser has for text. What is no reference stays.

## Errors

A mistake in a page is an `html.Error`, with the path to it. A page that is a constant is printed at compile time, so there the mistake stops the build.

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

A URL has the scheme `http`, `https`, `mailto`, `tel`, `sms`, `ftp` or `blob`, or none, or is a `png`, `jpeg`, `gif`, `webp`, `avif`, `bmp` or `x-icon` image as `data:`. One of SVG can hold code. This also holds for each URL in a `srcset` or `ping`, for what `<set>` and `<animate>` put into another attribute, and for where a `<meta http-equiv="refresh">` leads.

A browser moves some elements elsewhere, so these are refused, among others:

- a block in a `p`
- a link, button or form inside another of its kind
- `li`, `dt`, `dd` or a heading inside another of its kind
- wrong content in or around the parts of a table

## Example

The tested programs are in [examples/html.md](examples/html.md).
