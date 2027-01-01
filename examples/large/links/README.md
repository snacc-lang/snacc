# links
A JSON API over a store of links: `std.http` routes with shared state, one error type that says every failed answer, and `std.encoding.json`.

```sh
LINKS_KEY=sesame snacc run examples/large/links
curl -H 'authorization: Bearer sesame' -d '{"url": "https://example.org"}' http://127.0.0.1:8080/links
```

| Path | Does |
|---|---|
| `GET /links`, `GET /links/:id` | reads, for anybody |
| `POST /links`, `DELETE /links/:id` | writes, with the key |
