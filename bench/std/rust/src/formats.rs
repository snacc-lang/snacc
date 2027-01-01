use crate::bench::{Bench, Dice};
use serde::{Deserialize, Serialize};
use sonic_rs::JsonContainerTrait;
use std::hint::black_box;

#[derive(Deserialize)]
#[allow(dead_code)]
struct User {
    id: i64,
    screen_name: String,
    followers_count: i64,
    verified: bool,
}
#[derive(Deserialize)]
#[allow(dead_code)]
struct Status {
    id: i64,
    text: String,
    retweet_count: i64,
    user: User,
}
#[derive(Deserialize)]
struct Feed {
    statuses: Vec<Status>,
}
#[derive(Serialize, Deserialize)]
struct Row {
    id: i64,
    name: String,
    score: f64,
    on: bool,
}

pub fn all(bench: &mut Bench) {
    let twitter = bench.input("twitter.json");
    for (name, text) in [
        ("twitter", twitter.clone()),
        ("catalog", bench.input("citm_catalog.json")),
        ("canada", bench.input("canada.json")),
    ] {
        let case = format!("json.value.{name}");
        bench.case(&case, "serde_json", 1, || {
            i64::from(black_box(serde_json::from_str::<serde_json::Value>(&text).unwrap()).is_object())
        });
        bench.case(&case, "sonic-rs", 1, || {
            i64::from(black_box(sonic_rs::from_str::<sonic_rs::Value>(&text).unwrap()).as_object().is_some())
        });
        bench.case(&case, "simd-json", 1, || {
            let mut bytes = text.clone().into_bytes();
            black_box(simd_json::to_borrowed_value(&mut bytes).unwrap());
            1
        });
        let value: serde_json::Value = serde_json::from_str(&text).unwrap();
        let other: sonic_rs::Value = sonic_rs::from_str(&text).unwrap();
        let case = format!("json.print.{name}");
        bench.case(&case, "serde_json", 1, || black_box(serde_json::to_string(&value).unwrap()).len() as i64);
        bench.case(&case, "sonic-rs", 1, || black_box(sonic_rs::to_string(&other).unwrap()).len() as i64);
    }
    bench.case("json.typed.twitter", "serde_json", 1, || {
        serde_json::from_str::<Feed>(&twitter).unwrap().statuses.len() as i64
    });
    bench.case("json.typed.twitter", "sonic-rs", 1, || {
        sonic_rs::from_str::<Feed>(&twitter).unwrap().statuses.len() as i64
    });
    let rows: Vec<Row> = Dice::new()
        .places(1000, 16_000_000)
        .into_iter()
        .enumerate()
        .map(|(i, n)| Row { id: i as i64, name: format!("row {i}"), score: n as f64 / 1000.0, on: i % 2 == 0 })
        .collect();
    let list = serde_json::to_string(&rows).unwrap();
    let each: Vec<String> = rows.iter().map(|row| serde_json::to_string(row).unwrap()).collect();
    macro_rules! json {
        ($json:ident, $peer:literal) => {
            bench.case("json.rows.parse", $peer, rows.len(), || {
                $json::from_str::<Vec<Row>>(&list).unwrap().len() as i64
            });
            bench.case("json.rows.print", $peer, rows.len(), || {
                black_box($json::to_string(&rows).unwrap()).len() as i64
            });
            bench.case("json.row.parse", $peer, rows.len(), || {
                each.iter().map(|t| $json::from_str::<Row>(t).unwrap().id).sum()
            });
            bench.case("json.row.print", $peer, rows.len(), || {
                rows.iter().map(|row| black_box($json::to_string(row).unwrap()).len() as i64).sum()
            });
            bench.case("json.row.value", $peer, rows.len(), || {
                each.iter().filter(|t| !black_box($json::from_str::<$json::Value>(t).unwrap()).is_null()).count() as i64
            });
        };
    }
    use sonic_rs::JsonValueTrait;
    json!(serde_json, "serde_json");
    json!(sonic_rs, "sonic-rs");

    let print = || {
        let mut writer = csv::Writer::from_writer(Vec::new());
        for row in &rows {
            writer.serialize(row).unwrap();
        }
        writer.into_inner().unwrap()
    };
    let table = print();
    bench.case("csv.parse", "csv", rows.len(), || {
        csv::Reader::from_reader(&table[..]).deserialize().collect::<Result<Vec<Row>, _>>().unwrap().len() as i64
    });
    bench.case("csv.print", "csv", rows.len(), || black_box(print()).len() as i64);

    let novel = bench.input("sherlock.txt");
    packing(bench, "novel", novel.as_bytes());
    packing(bench, "twitter", twitter.as_bytes());
    packing(bench, "1k", &novel.as_bytes()[10_000..11_000]);
}

/// The level of each that packs about as small as the library with so many tries.
fn packing(bench: &mut Bench, name: &str, plain: &[u8]) {
    for (tries, level) in [(1, 1), (8, 6)] {
        bench.case(format!("Deflate.pack.{tries}.{name}"), "libdeflate", 1, || {
            let mut packer = libdeflater::Compressor::new(libdeflater::CompressionLvl::new(level).unwrap());
            let mut out = vec![0; packer.deflate_compress_bound(plain.len())];
            packer.deflate_compress(plain, &mut out).unwrap() as i64
        });
    }
    let mut packer = libdeflater::Compressor::new(libdeflater::CompressionLvl::new(6).unwrap());
    let mut packed = vec![0; packer.deflate_compress_bound(plain.len())];
    let size = packer.deflate_compress(plain, &mut packed).unwrap();
    bench.case(format!("Deflate.unpack.{name}"), "libdeflate", 1, || {
        let mut out = vec![0; plain.len()];
        libdeflater::Decompressor::new().deflate_decompress(&packed[..size], &mut out).unwrap() as i64
    });
    for (tries, level) in [(1, 3), (8, 6)] {
        bench.case(format!("Zstd.pack.{tries}.{name}"), "zstd", 1, || {
            zstd::bulk::compress(plain, level).unwrap().len() as i64
        });
    }
    let packed = zstd::bulk::compress(plain, 6).unwrap();
    bench.case(format!("Zstd.unpack.{name}"), "zstd", 1, || {
        zstd::bulk::decompress(&packed, plain.len()).unwrap().len() as i64
    });
}
