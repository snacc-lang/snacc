# pantry
Serves a directory over HTTP: listings, Markdown as pages, ranges, gzip and zstd, HTTP/2 over TLS, uploads and a login, with `http.Files` and what else `std.http` has for a site.

```sh
snacc run examples/pantry docs
snacc build examples/pantry --out pantry
PANTRY_LOGIN=ann:sesame ./pantry docs --cert chain.pem --key key.pem -b 0.0.0.0 --upload 100M
```

- It listens on `127.0.0.1` until `--bind` says something else, and shows nothing outside of the directory: no link out of it, no file that begins with a dot, no pipe.
- `--token` lets in who sends it as `Authorization: Bearer`, `--cors` lets pages of another site read, `--rate` counts the requests of each address.
- `?raw` behind a Markdown file gives its source.
- Each answer is a line on the standard error output, with `--json` an object.
- Ctrl-C lets the answers under way finish for 10 seconds.
