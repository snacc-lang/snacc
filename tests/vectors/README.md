# Vectors

What others say a hash, a code, a key or what a text holds has to be. The files are a [package of their own](https://github.com/snacc-lang/vectors), which says where each is from and under which licence. Fetch it once, then the suite and `snacc test tests/vectors/FILE.sn` find it:

```sh
cd tests/vectors && snacc package fetch
```

| File | Compares |
|---|---|
| `hashes.sn`, `blake.sn`, `argon2.sn` | hashes of NIST, BLAKE and Argon2 |
| `keyed.sn`, `sealed.sn` | codes and keys, sealed messages |
| `curves.sn`, `prime.sn`, `rsa.sn` | agreement and signatures, P-256, P-384 and P-521, RSA |
| `mlkem.sn`, `xwing.sn`, `hpke.sn` | ML-KEM, X-Wing, HPKE |
| `mldsa.sn`, `slhdsa.sn` | ML-DSA and SLH-DSA, of the second a few cases of each group, since a signature has up to 50 kB |
| `pkcs8.sn`, `spki.sn`, `written.sn` | keys in files |
| `limbo.sn` | certificates |
| `toml.sn`, `csv.sn`, `gitignore.sn` | those formats |
| `markdown.sn` | the examples of CommonMark, and input that would cost a careless reader quadratic time |
| `regex.sn` | the cases of the Rust crate `regex`, without those of what `std.regex` does not have |
| `unicode.sn` | the files of Unicode, read again, with the tables |
| `zones.sn` | time zones |

Each test counts what it compared, so a file that is cut or no longer understood is noticed.
