// The work of `blocks.sn` as Rust writes it, with the standard library and nothing else:
//   rustc -C opt-level=3 bench/std/blocks.rs -o bin/blocks-rs && bin/blocks-rs
use std::convert::TryInto;
use std::hint::black_box;
use std::time::Instant;

fn measure<R>(name: &str, mut run: impl FnMut() -> R) {
    let mut times = 1u32;
    loop {
        let begin = Instant::now();
        for _ in 0..times {
            black_box(run());
        }
        if begin.elapsed().as_millis() >= 2 {
            break;
        }
        times *= 2;
    }
    let mut all: Vec<f64> = (0..50)
        .map(|_| {
            let begin = Instant::now();
            for _ in 0..times {
                black_box(run());
            }
            begin.elapsed().as_nanos() as f64 / f64::from(times)
        })
        .collect();
    all.sort_by(f64::total_cmp);
    println!("{name:<20} {:>10.2} us", all[25] / 1000.0);
}

fn main() {
    const SIZE: usize = 64 * 1024;
    let small: Vec<u8> = (0..SIZE).map(|i| b'a' + ((i * 7 + i / 13) % 26) as u8).collect();
    let ints: Vec<i64> = (0..SIZE as i64 / 8).map(|i| (i * 2_654_435_761) % 1_000_003).collect();
    let same = ints.clone();
    let numerals: Vec<String> = ints.iter().map(ToString::to_string).collect();
    let small = black_box(small);
    let ints = black_box(ints);
    measure("sum.bytes", || small.iter().map(|&c| u64::from(c)).sum::<u64>());
    measure("sum.ints", || ints.iter().sum::<i64>());
    measure("max.ints", || ints.iter().max().copied());
    measure("max.bytes", || small.iter().max().copied());
    measure("count.byte", || small.iter().filter(|&&c| c == b'q').count());
    measure("find.byte", || small.iter().position(|&c| c == b'!'));
    measure("has.byte", || small.contains(&b'!'));
    measure("has.int", || ints.contains(&-1));
    measure("any", || small.iter().any(|&c| c > 200));
    measure("equal.ints", || ints == same);
    measure("fill", || vec![7u8; SIZE]);
    measure("copy", || small.clone());
    measure("reversed", || small.iter().rev().copied().collect::<Vec<u8>>());
    measure("map", || ints.iter().map(|n| n + 1).collect::<Vec<i64>>());
    measure("filter", || ints.iter().copied().filter(|n| n % 2 == 0).collect::<Vec<i64>>());
    measure("parse", || numerals.iter().filter_map(|t| t.parse::<i64>().ok()).sum::<i64>());
    measure("ones", || ints.iter().map(|n| u64::from(n.count_ones())).sum::<u64>());
    measure("read.u64", || {
        small.chunks_exact(8).fold(0u64, |s, w| s.wrapping_add(u64::from_le_bytes(w.try_into().unwrap())))
    });
    measure("read.u32.big", || {
        small.chunks_exact(4).fold(0u32, |s, w| s.wrapping_add(u32::from_be_bytes(w.try_into().unwrap())))
    });
}
