# std.markdown

`std.markdown` parses [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/), with GitHub's tables and strikethrough, into a tree that you can walk or turn into HTML. Every string is a valid document, so parsing cannot fail.

```
use std.html
use std.markdown

main := (sys: System) -> Result((), html.Error) {
    blocks := markdown.parse("# Cats\n\nThey *purr*.")
    sys.stdout.print(html.print(&blocks.html(ids = Some("")))?, end = "")
    Ok(())
}
```
```output
<h1 id="cats">Cats</h1>
<p>They <em>purr</em>.</p>
```

## The tree
`markdown.parse` returns a plain `List(markdown.Block)`, so you walk, slice and join it with the list functions. Quotes and list items hold lists of blocks too. Link definitions are not in the tree, since each link already has its address.

| `Block` | Holds |
|---|---|
| `Paragraph(inner)` | a `List(markdown.Inline)` |
| `Heading(heading)` | `level`, `id` and `inner` |
| `Code(code)` | `lang`, `meta` and `text` |
| `Quote(blocks)` | a `List(markdown.Block)` |
| `Listing(listing)` | `start`, which an ordered one has, `tight` and `items` |
| `Table(table)` | `aligns`, `head` and `rows`. An `Align` is `Left`, `Center`, `Right` or `Free` |
| `Html(markup)` | raw HTML as it was written |
| `Rule` | a line across the page |

| `Inline` | Holds |
|---|---|
| `Text(text)`, `Code(text)` | a `str` |
| `Emphasis(inner)`, `Strong(inner)`, `Strike(inner)` | a `List(markdown.Inline)` |
| `Link(link)`, `Image(link)` | `address`, `title` and `inner`, which is the text of a link and the description of an image |
| `Html(markup)` | raw HTML as it was written |
| `Soft`, `Hard` | a line end, and one that breaks the line |

To build a table of contents, walk over the headings:

```test
use std.lists
use std.markdown

contents := (text: &str) -> List((int, str, str)) {
    mut out: List((int, str, str)) = []
    for block in &markdown.parse(text) {
        if block is Heading(heading) {
            out.push((heading.level, heading.id.copy(), heading.inner.plain()))
        }
    }
    out
}
test "headings" {
    contents("# A *big* cat\n\n## A big cat") == [(1, "a-big-cat", "A big cat"), (2, "a-big-cat-1", "A big cat")]
}
```

## Heading ids

An id is made the way GitHub does it: the text in lowercase, without punctuation, with `-` for each space, and with a number added when it is taken. Images are not part of it. When nothing is left the id is empty.

**The page gets these ids only when you ask for them with `ids`**, since an id can be in a page once, and what somebody else wrote would take yours:

| `ids` | For | A heading `# Top` | A link `[x](#top)` |
|---|---|---|---|
| `None`, the default | a comment, or any text that is not yours | `<h1>` | its text `x` |
| `Some("")` | the one text of a page | `<h1 id="top">` | `<a href="#top">` |
| `Some("a-")` | one of several texts, each with its own | `<h1 id="a-top">` | `<a href="#a-top">` |

## Writing HTML
A block is an `html.Part`, and so is a list of them. `blocks.html` returns the same parts and lets you change how they are written:

| Parameter | Is |
|---|---|
| `trust` | whether raw HTML is written as it is. By default it shows as text |
| `code` | a function that writes a `Code`. The default is `code.element()` |
| `link` | a function that writes a `Link`, given its `inner` as parts. The default is `link.element(inner)` |
| `word` | a function that writes inline code, except inside a link |
| `ids` | what stands in front of the [ids](#heading-ids) of headings. By default they have none |

```test
use std.html
use std.markdown

marked := (code: &markdown.Code) -> any html.Part {
    code.lang == "sn" => html.pre(code.text.copy()).class("snacc")
    code.element()
}
test "code of our own" {
    blocks := markdown.parse("```sn\nx := 1\n```")
    html.print(&blocks.html(code = marked)) == Ok("<pre class=\"snacc\">\nx := 1\n</pre>\n")
}
```

**Trusted raw HTML is not checked at all. Only trust text that you wrote yourself.**

Text is escaped by [`std.html`](html.md). About links:

- A link or image with a scheme that `std.html` refuses is written as its text, unless your own `link` does something else with it.
- A link to a `#name` that no heading of the text has, or without `ids`, is written as its text too, and your `link` does not see it. With `trust` it stays, and is an error in a whole `html.html` when nothing there has that id.
- `link.href()` is the address as the page writes it, with `%` escapes for what a URL cannot hold.
- HTML allows no link inside a link, so only the text of an inner one is written.

## Limits
- `markdown.parse` takes time in proportion to the length of the text, whatever is in it.
- What links take from definitions like `[a]: /long` is as long as the text at most, or 100 KB. Further ones stay text.
- `depth`, 64 by default, limits how deeply quotes and list items can nest, and spans too. Deeper markers stay in the text.
- A short table row is filled with empty cells. A document gets at most as many of those as it has bytes, and a table ends at the row that would need more.

## Example

The tested programs are in [examples/markdown.md](examples/markdown.md).
