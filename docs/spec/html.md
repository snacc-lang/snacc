# HTML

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

What an element needs is a parameter of its function: `html.img("cat.webp", alt = "a cat")`. Everything else is a method. `.class("a b")` adds to the classes, `.id("top")` sets the id, `.set("title", "x")` any attribute, `.flag("hidden", is_old)` one without a value, and `.maybe("lang", found)` one that may be missing. `html.element("svg", inner)` makes one that has no function here, and `html.void("circle")` one without an end.

A component is a function that gives an `html.Element`. A type of yours can stand in a page when it is an `html.Part`:

```
use std.html

User := (name: str) {
    put := (&self, to: &mut html.Writer) { html.b(self.name.copy()).class("user").put(to) }
}
greeting := (user: User) -> html.Element { html.p(["Hello ", user]) }
```

## What is refused
`html.print` escapes text for where it stands. What a browser would read as another page is an `html.Error`, with the path to it. A page that is a constant is printed while compiling, so there it is a mistake of the program.

| Page | Error |
|---|---|
| `html.a("x", href = "javascript:f()")` | ``a: `javascript:f()` has a scheme that can run code`` |
| `html.p(html.div("x"))` | ``p: a browser moves `<div>` out of `<p>` `` |
| two elements with `.id("top")` | ``div > p: the id `top` is there twice`` |
| `html.a("x", href = "#gone")` in an `html.html` | ``html > body > a: `#gone` is on no element`` |
| `.set("onclick", "f()")` | ``div: `onclick` cannot be a name here`` |
| `html.style("</style>")` | ``style: the text would end `<style>` `` |

`html.Trusted("<b>x</b>")` is written as it is. It is meant for markup that a program made, never for what a user wrote.
