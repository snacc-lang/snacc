# Markdown

`std.markdown` reads [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/), with the tables and strikethrough of GitHub and ids on headings. Every text is a document, so reading one cannot fail.

```
use std.html
use std.markdown

main := (sys: System) -> Result((), html.Error) {
    blocks := markdown.parse("# Cats\n\nThey *purr*.")
    sys.stdout.print(html.print(&blocks)?, end = "")
    Ok(())
}
```
```output
<h1 id="cats">Cats</h1>
<p>They <em>purr</em>.</p>
```

## The tree
`markdown.parse` gives a `List(markdown.Block)`. A list and not a type around it, so that it is walked, cut and joined with what lists have, and a list of blocks is what a quote and a list item hold too. Link definitions are not in it: their links have the address already.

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

A table of contents is a walk over the headings:

```test
use std.lists
use std.markdown

contents := (text: &str) -> List((int, str, str)) {
    mut out: List((int, str, str)) = []
    for block in &markdown.parse(text) {
        if block is Heading(heading) {
            out.push!((heading.level, heading.id.copy(), heading.inner.plain()))
        }
    }
    out
}
test "headings" {
    contents("# A *big* cat\n\n## A big cat") == [(1, "a-big-cat", "A big cat"), (2, "a-big-cat-1", "A big cat")]
}
```

The id is the one that GitHub gives: the text in lower case, without punctuation, with `-` for each space, and with a number when it is taken. Images are not part of it. It is empty when nothing is left, and then the heading has none in the page.

## Pages
A block is an `html.Part`, and so is a list of them. `blocks.html` gives the same parts with choices:

| Parameter | Is |
|---|---|
| `trust` | whether raw HTML is written as it is. Without it, it shows as text |
| `code` | what writes a `Code`. `code.element()` is what is done otherwise |
| `link` | what writes a `Link`, given its `inner` as parts. `link.element(inner)` is what is done otherwise |
| `word` | what writes the code within a line, but for that in a link |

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

Text is escaped by `std.html`. A link or image whose scheme a page refuses is written as its text, unless a `link` of your own makes something else of it. A link to `#name` that no heading or element has is still an error of a whole `html.html`. `link.href()` is the address as a page writes it, with `%` for what a URL cannot hold. A page has no link inside of a link, so of an inner one only the text is written.

Raw HTML that is trusted is not looked at. Trust only what you wrote yourself.

## Limits
`markdown.parse` takes time in proportion to the text, whatever it holds. `depth`, 64 unless it is given, is how many quotes and list items can stand in each other, and how many spans. The markers of deeper ones stay in the text.

A row of a table that is short gets empty cells. A document gets as many of those as it has bytes, and a table ends at the row that would need more.
