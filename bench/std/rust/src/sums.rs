use crate::bench::{Bench, Dice};
use base64_simd::STANDARD;
use crc_fast::{CrcAlgorithm, checksum};
use hex_simd::AsciiCase;
use std::hint::black_box;

pub fn all(bench: &mut Bench) {
    for size in [8usize, 40, 1000, 1_000_000] {
        let mut dice = Dice::new();
        let times = if size < 10_000 { 10_000 / size } else { 1 };
        let blocks: Vec<Vec<u8>> = (0..times).map(|_| dice.bytes(size)).collect();
        let mut each = |name: &str, peer: &'static str, of: fn(&[u8]) -> i64| {
            bench.case(format!("{name}.{size}"), peer, times, || {
                blocks.iter().fold(0i64, |sum, one| sum.wrapping_add(of(one)))
            });
        };
        each("adler32", "simd-adler32", |b| i64::from(simd_adler32::adler32(&b)));
        each("crc32", "crc-fast", |b| checksum(CrcAlgorithm::Crc32IsoHdlc, b) as i64);
        each("crc32c", "crc-fast", |b| checksum(CrcAlgorithm::Crc32Iscsi, b) as i64);
        each("crc64", "crc-fast", |b| checksum(CrcAlgorithm::Crc64Xz, b) as i64);
        each("xxh3", "xxhash-rust", |b| xxhash_rust::xxh3::xxh3_64(b) as i64);
        each("xxh64", "xxhash-rust", |b| xxhash_rust::xxh64::xxh64(b, 0) as i64);
        each("hex.print", "hex-simd", |b| {
            black_box(hex_simd::encode_to_string(b, AsciiCase::Lower)).len() as i64
        });
        each("base64.print", "base64-simd", |b| black_box(STANDARD.encode_to_string(b)).len() as i64);
        let hexes: Vec<String> = blocks.iter().map(|b| hex_simd::encode_to_string(b, AsciiCase::Lower)).collect();
        let packed: Vec<String> = blocks.iter().map(|b| STANDARD.encode_to_string(b)).collect();
        bench.case(format!("hex.parse.{size}"), "hex-simd", times, || {
            hexes.iter().map(|t| i64::from(hex_simd::decode_to_vec(t).unwrap()[size - 1])).sum()
        });
        bench.case(format!("base64.parse.{size}"), "base64-simd", times, || {
            packed.iter().map(|t| i64::from(STANDARD.decode_to_vec(t).unwrap()[size - 1])).sum()
        });
    }
}
