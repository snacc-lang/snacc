# kv

A key-value server that speaks RESP2, the protocol of [Redis](https://redis.io), so `redis-cli` and `redis-benchmark` work with it. It has strings, lists, hashes, sets, expiry, pub/sub and an append-only log. It is written in snacc with nothing but the public part of `std`.

```
snacc build examples/large/kv --out bin/kv
bin/kv serve --aof data.aof
bin/kv send set greeting hello
bin/kv send subscribe news
bin/kv bench -P 16
```

A process that is killed loses nothing that it answered, since each change is handed to the system before its reply leaves. `--fsync always` also keeps it when the machine stops, and `everysec`, the default, loses at most a second then. A request that was cut off at the end of the log is dropped at the next start.

## What is not here

Sorted sets, streams, transactions, scripts, `SCAN`, more than one database, replication, clusters and passwords. It listens on this machine alone unless `--bind` says something else, and whoever reaches it can do everything.

## How it is built

| Read | For |
|---|---|
| `resp.sn` | the protocol, both ways |
| `store.sn` | the keys and when they end |
| `commands.sn`, `commands/` | what each command does, and what of it the log gets |
| `log.sn`, `pubsub.sn` | the append-only log, and who listens to what |
| `server.sn` | the connections, and the one lock that they share |
| `main.sn`, `client.sn`, `bench.sn` | the command line, and the other side of the protocol |

Each connection has two tasks, one that answers and one that writes what others publish. Requests that came together are answered under one turn of the lock, just before the connection waits for more: `server.sn` does that in what `io.lines` reads from. Changes and their records happen under the same lock, so the log has them in the order in which they took effect.
