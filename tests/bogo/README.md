# BoGo

The tests that BoringSSL has for TLS, and that Go and rustls use as well. Its runner is the other side of each connection and does one thing wrong at a time. `main.sn` is what it starts on our side, and `without.json` names the tests that `std.crypto.tls` does not pass on purpose, each with the reason.

This is no part of the suite, since it needs Go and the source of BoringSSL. Run it after a change in `std/crypto/tls`:

```
snacc build tests/bogo --library compiler --out /tmp/shim
git clone https://boringssl.googlesource.com/boringssl
cd boringssl
git checkout 2a7ca5404e13
cd ssl/test/runner
go test -run TestAll -shim-path /tmp/shim -shim-config SNACC/tests/bogo/without.json -loose-errors -allow-unimplemented
```

It takes about a minute, and nothing may fail. Tests with a flag that `main.sn` does not know are skipped, and so are those where the two sides have no version in common.
