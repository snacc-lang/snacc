# std.html

Tested programs for [std.html](../html.md): escaping, mixed content, attributes, a whole page and the errors.

```test
use std.html
use std.lists

written := (part: html.Element) -> str {
    html.print(&part) is { Ok(text) => text, Err(why) => why.str() }
}
card := (name: &str) -> html.Element { html.section([html.h2(name.copy()), html.hr()]).class("card") }

test "text is escaped where it stands" {
    written(html.p("a < b & c")) == "<p>a &lt; b &amp; c</p>"
    written(html.p("").set("title", "\"x\"")) == "<p title=\"&quot;x&quot;\"></p>"
    written(html.p(html.Trusted("<b>x</b>"))) == "<p><b>x</b></p>"
}
test "parts that differ, and one that is missing" {
    none: Option(str) = None
    written(html.p(["a ", 1, html.br(), ["b", "c"], none])) == "<p>a 1<br>bc</p>"
    written(html.div(["x", "y"].map(card))).len() > 90
}
test "attributes" {
    written(html.div().id("a").class("b").class("c")) == "<div id=\"a\" class=\"b c\"></div>"
    written(html.div().flag("hidden").flag("inert", False)) == "<div hidden></div>"
    written(html.div().maybe("lang", Some("fr")).maybe("dir", None)) == "<div lang=\"fr\"></div>"
}
test "elements with attributes of their own" {
    written(html.a("x", href = "/y?a=1&b=2")) == "<a href=\"/y?a=1&amp;b=2\">x</a>"
    written(html.img("a.webp", alt = "")) == "<img src=\"a.webp\" alt=\"\">"
    written(html.input("q", kind = "search")) == "<input type=\"search\" name=\"q\">"
    written(html.label("Name", id = "n")) == "<label for=\"n\">Name</label>"
    written(html.select(html.option("One", value = "1", selected = True), name = "s"))
        == "<select name=\"s\"><option value=\"1\" selected>One</option></select>"
    written(html.textarea("t", value = "a")) == "<textarea name=\"t\">\na</textarea>"
    written(html.form(html.button("Go", submit = True), action = "/go"))
        == "<form action=\"/go\" method=\"post\"><button type=\"submit\">Go</button></form>"
    written(html.details("x", open = True)) == "<details open>x</details>"
    written(html.time("today", at = "2026-01-02")) == "<time datetime=\"2026-01-02\">today</time>"
    written(html.progress(1, max = 3)) == "<progress value=\"1\" max=\"3\"></progress>"
    written(html.iframe("/map", title = "Map")) == "<iframe src=\"/map\" title=\"Map\"></iframe>"
    written(html.audio("a.ogg")) == "<audio src=\"a.ogg\" controls></audio>"
    written(html.video("a.webm")) == "<video src=\"a.webm\" controls></video>"
}
test "a whole page" {
    head := html.head([
        html.charset()
        html.title("Cats")
        html.meta("viewport", content = "width=device-width")
        html.link("stylesheet", href = "/a.css")
        html.style("p > a \{ color: red \}")
        html.script("/a.js")
        html.inline("let a = 1 < 2")
    ])
    page := written(html.html([head, html.body(html.main("Hi"))], lang = "en"))
    page.len() > 300
}
test "names without a function" {
    written(html.element("svg", html.element("circle").set("r", "1")))
        == "<svg><circle r=\"1\"></circle></svg>"
    written(html.element("iframe").srcdoc(html.Trusted("<p>x")))
        == "<iframe srcdoc=\"&lt;p&gt;x\"></iframe>"
}
test "mistakes" {
    written(html.a("x", href = "javascript:f()"))
        == "a: `javascript:f()` has a scheme that is not allowed"
    html.print(&html.div("x").set("onclick", "f()"))
        == Err(html.Error("div", html.Problem.BadName("onclick")))
    written(html.p(html.div())) == "p: a browser moves `<div>` out of `<p>`"
    written(html.div([html.p().id("a"), html.p().id("a")]))
        == "div > p: the id `a` is there twice"
    written(html.html(html.body(html.a("x", href = "#b"))))
        == "html > body > a: `#b` is on no element"
}
test "the elements that only hold others" {
    all := [
        html.abbr()
        html.address()
        html.article()
        html.aside()
        html.b()
        html.blockquote()
        html.body()
        html.canvas()
        html.caption()
        html.cite()
        html.code()
        html.colgroup()
        html.datalist()
        html.dd()
        html.del()
        html.dfn()
        html.dialog()
        html.div()
        html.dl()
        html.dt()
        html.em()
        html.fieldset()
        html.figcaption()
        html.figure()
        html.footer()
        html.h1()
        html.h2()
        html.h3()
        html.h4()
        html.h5()
        html.h6()
        html.head()
        html.header()
        html.hgroup()
        html.i()
        html.ins()
        html.kbd()
        html.legend()
        html.li()
        html.main()
        html.mark()
        html.menu()
        html.nav()
        html.noscript()
        html.ol()
        html.p()
        html.picture()
        html.pre()
        html.rp()
        html.rt()
        html.ruby()
        html.s()
        html.samp()
        html.search()
        html.section()
        html.small()
        html.span()
        html.strong()
        html.sub()
        html.summary()
        html.sup()
        html.table()
        html.tbody()
        html.td()
        html.template()
        html.tfoot()
        html.th()
        html.thead()
        html.title()
        html.tr()
        html.u()
        html.ul()
        html.var()
    ]
    all.len() == 73
}
test "text for markup that is put together by hand" {
    html.escape("<a href='x'>\"&") == "&lt;a href=&apos;x&apos;&gt;&quot;&amp;"
    html.unescape("&lt;b&gt; &copy 2026 &#x41;") == "<b> \xC2\xA9 2026 A"
}
```
