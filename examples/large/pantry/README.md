# pantry
Serves a directory over HTTP: listings, Markdown as pages, ranges, gzip and zstd, HTTP/2 over TLS, uploads and a login, with `http.Files` and what else `std.http` has for a site.

```sh
snacc run examples/large/pantry docs
snacc build examples/large/pantry --out pantry
PANTRY_LOGIN=ann:sesame ./pantry docs --cert chain.pem --key key.pem -b 0.0.0.0 --upload 100M
```

- It listens on `127.0.0.1` until `--bind` says something else, and shows nothing outside of the directory: no link out of it, no file that begins with a dot, no pipe.
- `--token` lets in who sends it as `Authorization: Bearer`, `--cors` lets pages of another site read, `--rate` counts the requests of each address.
- `?raw` behind a Markdown file gives its source.
- Each answer is a line on the standard error output, with `--json` an object.
- Ctrl-C lets the answers under way finish for 10 seconds.

## How it is built

| Read | For |
|---|---|
| `main.sn`, `options.sn` | what is asked for, and the server around it all |
| `site.sn` | what is answered to each request |
| `site/` | `uploads.sn` keeps files from a form, `shelf.sn` is what the site needs of a directory |
| `pages.sn` | the pages: listings and Markdown |
| `pages/` | `highlight.sn` puts color into code, and the `style.css` |
