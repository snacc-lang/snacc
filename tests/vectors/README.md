# Vectors

What others say a hash, a code or a key has to be. `snacc test tests/vectors` compares `std.crypto` with it, and so does the suite.

| Directory | From | Licence |
|---|---|---|
| `nist/` | the Cryptographic Algorithm Validation Program of NIST, [secure hashing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/secure-hashing): CAVS 11.1 for SHA-2 and 19.0 for SHA-3 and SHAKE. The `LongMsg` files are left out, as they are 10 MB | public domain |
| `acvp/` | the sample files of the [ACVP server](https://github.com/usnistgov/ACVP-Server) of NIST, `gen-val/json-files/*/internalProjection.json` | public domain |
| `argon2.json` | made for this: 40 random inputs, and what OpenSSL gives for them. The case of RFC 9106 stands in `argon2.sn` | that of snacc |
| `blake2b.json.gz` | the cases of `blake2b` in `testvectors/blake2-kat.json` of [BLAKE2](https://github.com/BLAKE2/BLAKE2) | CC0-1.0 |
| `blake3.json` | `test_vectors/test_vectors.json` of [BLAKE3](https://github.com/BLAKE3-team/BLAKE3) | CC0-1.0 |
| `xwing.json` | `spec/test-vectors.json` of [draft-connolly-cfrg-xwing-kem](https://github.com/dconnolly/draft-connolly-cfrg-xwing-kem), version 11 | that of the IETF Trust for parts of a document that are code: BSD-3-Clause |
| `hpke.json.gz` | the cases for X25519 without a key that both have, of [draft-irtf-cfrg-hpke](https://github.com/cfrg/draft-irtf-cfrg-hpke), which became RFC 9180, and that for X-Wing with HKDF-SHA256 of [draft-ietf-hpke-pq](https://github.com/hpkewg/hpke-pq), version 5. Cut to these, and most fields renamed | that of the IETF Trust for parts of a document that are code: BSD-3-Clause |
| `wycheproof/` | [C2SP/wycheproof](https://github.com/C2SP/wycheproof), `testvectors_v1` at `cb2308fa39a7451e03405ef4796d62dc9924d82d` | Apache-2.0, `wycheproof/LICENSE` |

But for `blake2b.json.gz` and `hpke.json.gz` the files are as they came. The large ones are packed by `gzip -9n`. `hashes.sn` has the hashes of NIST, `blake.sn` those of BLAKE, `keyed.sn` codes and keys, `sealed.sn` messages, `curves.sn` agreement and signatures, `mlkem.sn` ML-KEM, `xwing.sn` X-Wing, `hpke.sn` HPKE, `mldsa.sn` ML-DSA, and `slhdsa.sn` SLH-DSA, with a few cases of each group, since a signature has up to 50 kB. Of the files for signatures only the groups with a context and without a hash in front are kept, which is what there is a function for here. Each test counts what it compared, so a file that is cut or no longer understood is noticed.
