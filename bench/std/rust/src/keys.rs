use crate::bench::{Bench, Dice};
use aws_lc_rs::aead::{AES_128_GCM, AES_256_GCM, Aad, Algorithm, CHACHA20_POLY1305, LessSafeKey, Nonce, UnboundKey};
use aws_lc_rs::kem::{Ciphertext, DecapsulationKey, ML_KEM_768};
use aws_lc_rs::signature::{self, KeyPair, UnparsedPublicKey};
use aws_lc_rs::{agreement, digest, hmac, rand};

fn sealed(key: &LessSafeKey, bytes: &[u8]) -> Vec<u8> {
    let mut out = Vec::with_capacity(bytes.len() + 16);
    out.extend_from_slice(bytes);
    key.seal_in_place_append_tag(Nonce::assume_unique_for_key([1; 12]), Aad::empty(), &mut out).unwrap();
    out
}

fn opened(key: &LessSafeKey, bytes: &[u8]) -> i64 {
    let mut out = bytes.to_vec();
    key.open_in_place(Nonce::assume_unique_for_key([1; 12]), Aad::empty(), &mut out).unwrap().len() as i64
}

pub fn all(bench: &mut Bench) {
    let key = |algorithm: &'static Algorithm| {
        LessSafeKey::new(UnboundKey::new(algorithm, &vec![7; algorithm.key_len()]).unwrap())
    };
    let secret = hmac::Key::new(hmac::HMAC_SHA256, &[7; 32]);
    for size in [64, 1000, 16_384] {
        let bytes = Dice::new().bytes(size);
        for (name, of) in [
            ("sha1", &digest::SHA1_FOR_LEGACY_USE_ONLY),
            ("sha256", &digest::SHA256),
            ("sha512", &digest::SHA512),
            ("sha3-256", &digest::SHA3_256),
        ] {
            bench.case(format!("{name}.{size}"), "aws-lc", 1, || i64::from(digest::digest(of, &bytes).as_ref()[0]));
        }
        bench.case(format!("blake2b.{size}"), "blake2b_simd", 1, || {
            i64::from(blake2b_simd::blake2b(&bytes).as_bytes()[0])
        });
        bench.case(format!("blake3.{size}"), "blake3", 1, || i64::from(blake3::hash(&bytes).as_bytes()[0]));
        bench.case(format!("hmac-sha256.{size}"), "aws-lc", 1, || i64::from(hmac::sign(&secret, &bytes).as_ref()[0]));
        for (name, of) in
            [("aes-128-gcm", &AES_128_GCM), ("aes-256-gcm", &AES_256_GCM), ("chacha20", &CHACHA20_POLY1305)]
        {
            let key = key(of);
            let hidden = sealed(&key, &bytes);
            bench.case(format!("{name}.seal.{size}"), "aws-lc", 1, || sealed(&key, &bytes).len() as i64);
            bench.case(format!("{name}.open.{size}"), "aws-lc", 1, || opened(&key, &hidden));
        }
    }
    let bytes = Dice::new().bytes(64);
    let random = rand::SystemRandom::new();
    let ed = signature::Ed25519KeyPair::generate().unwrap();
    let signed = ed.sign(&bytes);
    let public = UnparsedPublicKey::new(&signature::ED25519, ed.public_key().as_ref()).parse().unwrap();
    bench.case("ed25519.sign", "aws-lc", 1, || ed.sign(&bytes).as_ref().len() as i64);
    bench.case("ed25519.verify", "aws-lc", 1, || i64::from(public.verify_sig(&bytes, signed.as_ref()).is_ok()));
    let mine = agreement::PrivateKey::generate(&agreement::X25519).unwrap();
    let other = agreement::PrivateKey::generate(&agreement::X25519).unwrap().compute_public_key().unwrap();
    let peer = agreement::UnparsedPublicKey::new(&agreement::X25519, other.as_ref());
    bench.case("x25519", "aws-lc", 1, || {
        agreement::agree(&mine, peer.clone(), (), |secret| Ok(i64::from(secret.len() == 32))).unwrap()
    });
    let ec = signature::EcdsaKeyPair::generate(&signature::ECDSA_P256_SHA256_FIXED_SIGNING).unwrap();
    let mark = ec.sign(&random, &bytes).unwrap();
    let seen = UnparsedPublicKey::new(&signature::ECDSA_P256_SHA256_FIXED, ec.public_key().as_ref()).parse().unwrap();
    bench.case("p256.sign", "aws-lc", 1, || ec.sign(&random, &bytes).unwrap().as_ref().len() as i64);
    bench.case("p256.verify", "aws-lc", 1, || i64::from(seen.verify_sig(&bytes, mark.as_ref()).is_ok()));
    let lock = DecapsulationKey::generate(&ML_KEM_768).unwrap();
    let open = lock.encapsulation_key().unwrap();
    bench.case("mlkem768.encapsulate", "aws-lc", 1, || open.encapsulate().unwrap().0.as_ref().len() as i64);
    let (hidden, _) = open.encapsulate().unwrap();
    bench.case("mlkem768.decapsulate", "aws-lc", 1, || {
        i64::from(lock.decapsulate(Ciphertext::from(hidden.as_ref())).is_ok())
    });
}
