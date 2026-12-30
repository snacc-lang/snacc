# Vectors

What others say a hash, a code, a key or what a text holds has to be. `snacc test tests/vectors` compares `std` with it, and so does the suite.

| Directory | From | Licence |
|---|---|---|
| `nist/` | the Cryptographic Algorithm Validation Program of NIST, [secure hashing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/secure-hashing): CAVS 11.1 for SHA-2 and 19.0 for SHA-3 and SHAKE. The `LongMsg` files are left out, as they are 10 MB | public domain |
| `acvp/` | the sample files of the [ACVP server](https://github.com/usnistgov/ACVP-Server) of NIST, `gen-val/json-files/*/internalProjection.json` | public domain |
| `argon2.json` | made for this: 40 random inputs, and what OpenSSL gives for them. The case of RFC 9106 stands in `argon2.sn` | that of snacc |
| `blake2b.json.gz` | the cases of `blake2b` in `testvectors/blake2-kat.json` of [BLAKE2](https://github.com/BLAKE2/BLAKE2) | CC0-1.0 |
| `blake3.json` | `test_vectors/test_vectors.json` of [BLAKE3](https://github.com/BLAKE3-team/BLAKE3) | CC0-1.0 |
| `xwing.json` | `spec/test-vectors.json` of [draft-connolly-cfrg-xwing-kem](https://github.com/dconnolly/draft-connolly-cfrg-xwing-kem), version 11 | that of the IETF Trust for parts of a document that are code: BSD-3-Clause |
| `hpke.json.gz` | the cases for X25519 without a key that both have, of [draft-irtf-cfrg-hpke](https://github.com/cfrg/draft-irtf-cfrg-hpke), which became RFC 9180, and that for X-Wing with HKDF-SHA256 of [draft-ietf-hpke-pq](https://github.com/hpkewg/hpke-pq), version 5. Cut to these, and most fields renamed | that of the IETF Trust for parts of a document that are code: BSD-3-Clause |
| `noise.json` | the cases for NK, XX and IK with X25519 and SHA-256 in `cacophony.txt` and `snow.txt` of [snow](https://github.com/mcginty/snow). The first are those of [cacophony](https://github.com/haskell-cryptography/cacophony). Cut to these, and the fields renamed | cacophony: Unlicense, snow: MIT or Apache-2.0 |
| `commonmark.json` | `spec.json` of [CommonMark](https://spec.commonmark.org/0.31.2/spec.json) 0.31.2: its 652 examples | CC-BY-SA-4.0 |
| `toml.json.gz` | the cases for TOML 1.0 of [toml-test](https://github.com/toml-lang/toml-test) at `96fd088`, as one file with the documents in Base64 | MIT, `toml.LICENSE` |
| `zones.json` | TZif files that `zic -b slim` made of tzdata 2026f, in hex, and what `zdump -v` says of them around some changes | public domain |
| `csv.json` | the files of [csv-spectrum](https://github.com/max-mapper/csv-spectrum) and what they hold, as one file. Copyright Max Ogden | BSD-2-Clause |
| `gitignore.json.gz` | made for this: random rules and trees, and what `git check-ignore` of git 2.98 says of each path | that of snacc |
| `pkcs8.json` | private keys made by OpenSSL 3.5 for this test, and the examples of RFC 9881, appendix C | RFC: Revised BSD |
| `spki.json` | public keys made by OpenSSL 3.5 for this test | none |
| `limbo.json.gz` | [x509-limbo](https://github.com/C2SP/x509-limbo): what fits here, and each 40th of `bettertls`, with fewer fields | Apache-2.0 |
| `regex.json` | `testdata/*.toml` of the Rust crate [regex](https://github.com/rust-lang/regex) at `72d650cb0a880a01ab6dc2137c0888e8f89740f7`, as JSON | Apache-2.0 or MIT |
| `unicode/` | `DerivedGeneralCategory.txt`, `Scripts.txt` and `CaseFolding.txt` of the [Unicode Character Database](https://www.unicode.org/Public/18.0.0/ucd/) 18.0.0 | Unicode License v3 |
| `ristretto255.json` | RFC 9496, appendix A, and RFC 9497, A.1.1, as JSON | Revised BSD |
| `schnorr.json` | `bip-0340/test-vectors.csv` of the [BIPs](https://github.com/bitcoin/bips), as JSON | BSD-2-Clause, MIT or CC0-1.0 |
| `wycheproof/` | [C2SP/wycheproof](https://github.com/C2SP/wycheproof), `testvectors_v1` at `cb2308fa39a7451e03405ef4796d62dc9924d82d` | Apache-2.0, `wycheproof/LICENSE` |

But for `blake2b.json.gz`, `hpke.json.gz`, `noise.json`, `schnorr.json`, `ristretto255.json`, `pkcs8.json`, `spki.json` and `limbo.json.gz` the files are as they came. The large ones are packed by `gzip -9n`. `hashes.sn` has the hashes of NIST, `blake.sn` those of BLAKE, `keyed.sn` codes and keys, `sealed.sn` messages, `curves.sn` agreement and signatures, `mlkem.sn` ML-KEM, `xwing.sn` X-Wing, `hpke.sn` HPKE, `noise.sn` Noise, `prime.sn` P-256, P-384, P-521 and secp256k1, `ristretto255.sn` its RFC and an OPRF, `rsa.sn` RSA, `limbo.sn` certificates, `toml.sn`, `csv.sn` and `gitignore.sn` those formats, `pkcs8.sn` private keys in files, `mldsa.sn` ML-DSA, and `slhdsa.sn` SLH-DSA, with a few cases of each group, since a signature has up to 50 kB. `regex.sn` compares `std.regex` with the cases of `regex`, and leaves out those of what it does not have. `unicode.sn` reads the files of Unicode again and compares them with the tables. `zones.sn` has time zones. `markdown.sn` has the examples of CommonMark for `std.markdown`, and input that would cost a careless reader quadratic time. Of the files for signatures only the groups with a context and without a hash in front are kept, which is what there is a function for here. Each test counts what it compared, so a file that is cut or no longer understood is noticed.
