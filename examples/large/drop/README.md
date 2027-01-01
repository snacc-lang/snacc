# drop
Takes, lists, gives and removes files over HTTP, in `uploads/` below where it runs.

```sh
DROP_KEY=sesame snacc run examples/large/drop
curl -H 'authorization: Bearer sesame' -T photo.png http://127.0.0.1:8080/files/photo.png
```

- The limits are in `main`: 100 MB for a file, 200 connections, 16 requests at once, a head of 8 KB, and a rate for each address.
- A file is written beside its name and moved to it when it is all there, so a broken upload leaves nothing.
