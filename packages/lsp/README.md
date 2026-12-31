# lsp

Everything a language server needs to talk to an editor, in snacc. `snacc lsp` itself is built on it.

```sh
snacc package add https://github.com/snacc-lang/snacc --dir packages/lsp
```

It isn't a framework: you keep the loop, and there's no thread behind your back. This server shows the number of the line you point at:

```
use lsp
use std.encoding.json

main := (sys: System) -> Result {
    mut editor := lsp.connect(&sys.stdin, &sys.stdout)
    while editor.next!()? is Some(message) {
        message is {
            Request(request) => {
                if request.method == "exit" { break }
                Some(id) := &request.id else => continue
                request.method is {
                    "initialize" => editor.answer(id, &lsp.InitializeResult(
                        lsp.ServerInfo("lines", "1.0")
                        lsp.ServerCapabilities(hover = True)
                    ))?
                    "textDocument/hover" => {
                        got: Option(lsp.PositionParams) = editor.params(&request)?
                        if got is Some(asked) {
                            text := lsp.Markup(lsp.markup.plain, "line {asked.position.row()}")
                            editor.answer(id, &lsp.Hover(text))?
                        }
                    }
                    "shutdown" => editor.answer(id, &json.Null)?
                    _ => editor.refuse(id, lsp.code.method, "unknown method")?
                }
            }
            Broken(wrong) => editor.refuse(&wrong.id, wrong.code, wrong.why)?
            Response(_) => ()
        }
    }
    Ok(())
}
```

## The connection

| | |
|---|---|
| `lsp.connect(&input, &output, most = 256M)` | a `Connection` on any reader and writer |
| `next!()` | waits for a message, `None` when the input has ended |
| `take!()`, `has_more()` | what's here already, without waiting |
| `answer(id, &result)`, `refuse(id, code, why)` | reply to a request |
| `notify(method, &params)`, `request(id, method, &params)` | say or ask something yourself |

A message is a `Request` (a notification is one without an `id`), a `Response` or a `Broken`. A `Response` has `result()` and `error()`. A header without an end, a message larger than `most` and broken JSON all come as `Broken`, and the connection goes on.

`request.params` are JSON that nobody has read yet. `editor.params(&request)` gives them as the type you expect, or refuses the request and gives `None`. `request.read()` does the same without refusing. A method this package doesn't know is just your own record. `message.cancels()` is the id that `$/cancelRequest` takes back.

## The rest

- The records are named as in the specification, without the long tails: `InitializeParams`, `DidOpenParams`, `Diagnostic`, `CompletionItem`, `CodeAction`, `DocumentSymbol`. Numbers have names: `lsp.severity.warning`, `lsp.completion.function`, `lsp.symbol.record`.
- `lsp.Lines` turns offsets into positions and back, and applies changes to a text. `lsp.Encoding` counts in UTF-8, UTF-16 or UTF-32, and `lsp.agreed(&offered)` picks one.
- From `initialize`, `asked.encoding()` is what to count in and `asked.renaming()` what to put into `ServerCapabilities.rename`.
- `asked.applied(text, &encoding)` of a `DidChangeParams` is the text after the changes, and `lines.range(from, to, &encoding)` turns two offsets into a `Range`.
- `lsp.path(uri)` and `lsp.uri(path)` are for `file:` URIs.

[examples/large/ini](../../examples/large/ini) is a whole server with errors, hover, completion and rename, and a test that plays the editor.

`snacc doc lsp` shows every name, and `snacc test` runs the tests. It uses nothing but `std`, and no `raw`.
