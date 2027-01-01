//! The same work as `bench/std/{strings,maps,numbers}.sn`, one line for each case.

use std::collections::HashMap;
use std::hint::black_box;
use std::io::Write as _;
use std::time::Instant;

fn next(seed: u64) -> u64 {
    seed.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1)
}

struct Bench {
    filter: String,
}

impl Bench {
    /// The median of 15 samples, each long enough for the clock.
    fn case<T>(&self, name: &str, mut work: impl FnMut() -> T) {
        if !name.contains(&self.filter) {
            return;
        }
        let once = Instant::now();
        black_box(work());
        let each = once.elapsed().as_secs_f64().max(1e-9);
        let rounds = ((0.01 / each) as usize).max(1);
        let mut samples: Vec<f64> = (0..15)
            .map(|_| {
                let start = Instant::now();
                for _ in 0..rounds {
                    black_box(work());
                }
                start.elapsed().as_secs_f64() / rounds as f64
            })
            .collect();
        samples.sort_by(f64::total_cmp);
        println!("{name:16} {:9.2} µs", samples[7] * 1e6);
    }
}

#[derive(serde::Serialize, serde::Deserialize)]
struct Row {
    id: i64,
    name: String,
    score: f64,
    on: bool,
}

fn numbers(bench: &Bench) {
    let mut seed = 1u64;
    let mut ints: Vec<i64> = Vec::new();
    let mut floats: Vec<f64> = Vec::new();
    let mut rows: Vec<Row> = Vec::new();
    for i in 0..10_000 {
        seed = next(seed);
        ints.push((seed >> (1 + (seed >> 58) % 63)) as i64);
        floats.push((seed >> 40) as f64 / 1000.0);
        if i < 1000 {
            rows.push(Row { id: i as i64, name: format!("row {i}"), score: floats[i], on: i % 2 == 0 });
        }
    }
    let int_texts: Vec<String> = ints.iter().map(|n| n.to_string()).collect();
    let float_texts: Vec<String> = floats.iter().map(|x| format!("{x:?}")).collect();
    let hard: Vec<String> = floats.iter().map(|x| format!("{:?}", x / 3.0)).collect();
    let int_list = serde_json::to_string(&ints).unwrap();
    let float_list = serde_json::to_string(&floats).unwrap();
    let row_list = serde_json::to_string(&rows).unwrap();
    let mut writer = csv::Writer::from_writer(Vec::new());
    for row in &rows {
        writer.serialize(row).unwrap();
    }
    let table = String::from_utf8(writer.into_inner().unwrap()).unwrap();

    bench.case("int.print", || {
        let mut out: Vec<u8> = Vec::new();
        for n in &ints {
            write!(out, "{n}").unwrap();
        }
        out
    });
    bench.case("int.parse", || {
        int_texts.iter().filter_map(|t| t.parse::<i64>().ok()).fold(0u64, |a, n| a.wrapping_add(n as u64))
    });
    bench.case("float.print", || floats.iter().map(|x| x.to_string().len()).sum::<usize>());
    bench.case("float.parse", || float_texts.iter().filter_map(|t| t.parse::<f64>().ok()).sum::<f64>());
    bench.case("float.long", || hard.iter().filter_map(|t| t.parse::<f64>().ok()).sum::<f64>());
    bench.case("json.ints", || serde_json::from_str::<Vec<i64>>(&int_list).unwrap());
    bench.case("json.floats", || serde_json::from_str::<Vec<f64>>(&float_list).unwrap());
    bench.case("json.rows", || serde_json::from_str::<Vec<Row>>(&row_list).unwrap());
    bench.case("json.print.ints", || serde_json::to_string(&ints).unwrap());
    bench.case("json.print.rows", || serde_json::to_string(&rows).unwrap());
    bench.case("csv.parse", || {
        csv::Reader::from_reader(table.as_bytes()).deserialize().collect::<Result<Vec<Row>, _>>().unwrap()
    });
    bench.case("csv.print", || {
        let mut writer = csv::Writer::from_writer(Vec::new());
        for row in &rows {
            writer.serialize(row).unwrap();
        }
        writer.into_inner().unwrap()
    });
}

fn letters(count: usize, spread: u64) -> Vec<String> {
    let mut seed = 1u64;
    (0..count)
        .map(|_| {
            seed = next(seed);
            (0..3 + (seed >> 33) % spread)
                .map(|_| {
                    seed = next(seed);
                    (b'a' + ((seed >> 33) % 26) as u8) as char
                })
                .collect()
        })
        .collect()
}

fn strings(bench: &Bench) {
    let words = letters(12_000, 10);
    let near: Vec<String> = (0..1000).map(|i| format!("common/prefix/{}", words[i / 4])).collect();
    let text = words.join(" ");
    let lines = words.join("\n");
    bench.case("str.less", || near.windows(2).filter(|w| black_box(&w[0]) < &w[1]).count());
    bench.case("str.equal", || near.windows(2).filter(|w| black_box(&w[0]) == &w[1]).count());
    bench.case("str.split", || text.split(' ').map(str::to_owned).collect::<Vec<_>>());
    bench.case("str.lines", || lines.lines().map(str::to_owned).collect::<Vec<_>>());
    bench.case("str.join", || words.join(", "));
    bench.case("str.find.byte", || memchr::memchr(b'~', black_box(text.as_bytes())));
}

/// What `hash.of` of snacc does for an int and for a string, so that a map of both places its keys
/// alike and only the tables differ.
#[derive(Default)]
struct Mix(u64);

fn mix(a: u64, b: u64) -> u64 {
    let all = (a ^ b).wrapping_mul(0x9E3779B97F4A7C1);
    all ^ ((all as i64) >> 32) as u64
}

impl std::hash::Hasher for Mix {
    fn write(&mut self, bytes: &[u8]) {
        let words = bytes.chunks_exact(8);
        let rest = words.remainder();
        let mut out = words.fold(bytes.len() as u64, |out, word| {
            mix(out, u64::from_le_bytes(word.try_into().expect("eight")))
        });
        if !rest.is_empty() {
            let mut last = [0u8; 8];
            last[..rest.len()].copy_from_slice(rest);
            out = mix(out, u64::from_le_bytes(last));
        }
        self.0 = out;
    }
    // A string ends with this, which snacc has no use for.
    fn write_u8(&mut self, _: u8) {}
    fn write_i64(&mut self, n: i64) {
        self.0 = mix(0, n as u64);
    }
    fn finish(&self) -> u64 {
        self.0
    }
}

type Same<K, V> = HashMap<K, V, std::hash::BuildHasherDefault<Mix>>;

/// Get and set of ints and of short strings, in the map of std and in hashbrown as it comes, and in
/// the map of std with the hash of snacc.
fn maps(bench: &Bench) {
    let mut seed = 1u64;
    let (mut keys, mut others, mut names) = (Vec::new(), Vec::new(), Vec::new());
    for _ in 0..10_000 {
        seed = next(seed);
        keys.push((seed >> 1) as i64);
        seed = next(seed);
        others.push((seed >> 1) as i64);
        names.push(format!("key number {}", seed >> 40));
    }
    macro_rules! cases {
        ($map:ident, $of:literal) => {{
            let ints: $map<i64, i64> = keys.iter().enumerate().map(|(i, k)| (*k, i as i64)).collect();
            let texts: $map<String, i64> =
                names.iter().enumerate().map(|(i, k)| (k.clone(), i as i64)).collect();
            bench.case(concat!("map.insert", $of), || {
                let mut out: $map<i64, i64> = $map::default();
                for key in &keys {
                    out.insert(*key, 1);
                }
                out.len()
            });
            bench.case(concat!("map.hit", $of), || {
                keys.iter().filter_map(|k| ints.get(black_box(k))).sum::<i64>()
            });
            bench.case(concat!("map.miss", $of), || {
                others.iter().filter(|k| ints.contains_key(black_box(*k))).count()
            });
            bench.case(concat!("map.str", $of), || {
                names.iter().filter_map(|k| texts.get(black_box(k.as_str()))).sum::<i64>()
            });
            bench.case(concat!("map.change", $of), || {
                let mut out = ints.clone();
                let mut sum = 0;
                for key in &keys {
                    if let Some(n) = out.get_mut(black_box(key)) {
                        *n += 1;
                        sum += 1;
                    }
                }
                sum
            });
            bench.case(concat!("map.with", $of), || {
                let mut out: $map<i64, Vec<i64>> = $map::default();
                for key in &keys {
                    out.entry(key & 255).or_insert_with(Vec::new).push(1);
                }
                out.len()
            });
            bench.case(concat!("map.values", $of), || {
                ints.iter().map(|(k, n)| (*k, n + 1)).collect::<$map<i64, i64>>().len()
            });
            bench.case(concat!("map.count", $of), || {
                let mut out: $map<i64, i64> = $map::default();
                for key in &keys {
                    *out.entry(key & 255).or_insert(0) += 1;
                }
                out.len()
            });
        }};
    }
    use hashbrown::HashMap as Brown;
    cases!(HashMap, "");
    cases!(Brown, ".brown");
    cases!(Same, ".same");
}

fn main() {
    let bench = Bench { filter: std::env::args().nth(1).unwrap_or_default() };
    numbers(&bench);
    strings(&bench);
    maps(&bench);
}
