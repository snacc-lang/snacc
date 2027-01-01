use crate::bench::{Bench, Dice};
use std::hint::black_box;

pub fn all(bench: &mut Bench) {
    let mut dice = Dice::new();
    let (mut wide, mut small, mut floats) = (Vec::new(), Vec::new(), Vec::new());
    for _ in 0..10_000 {
        let by = dice.below(63);
        wide.push(dice.int() >> by);
        small.push(dice.below(1000) as i64);
        floats.push(dice.below(16_000_000) as f64 / 1000.0);
    }
    let thirds: Vec<f64> = floats.iter().map(|x| x / 3.0).collect();
    let text = |all: &[i64]| all.iter().map(ToString::to_string).collect::<Vec<_>>();
    let shown = |all: &[f64]| all.iter().map(ToString::to_string).collect::<Vec<_>>();
    let (wides, smalls, shorts, longs) = (text(&wide), text(&small), shown(&floats), shown(&thirds));
    let count = wide.len();
    for (name, all) in [("int.parse", &wides), ("int.parse.small", &smalls)] {
        bench.case(name, "std", count, || {
            all.iter().filter_map(|t| t.parse::<i64>().ok()).fold(0, i64::wrapping_add)
        });
    }
    for (name, all) in [("int.print", &wide), ("int.print.small", &small)] {
        bench.case(name, "itoa", count, || {
            let mut out: Vec<u8> = Vec::new();
            let mut room = itoa::Buffer::new();
            for n in all {
                out.extend_from_slice(room.format(*n).as_bytes());
            }
            out.len() as i64
        });
    }
    for (name, all) in [("int.str", &wide), ("int.str.small", &small)] {
        bench.case(name, "itoa", count, || {
            all.iter().map(|n| black_box(itoa::Buffer::new().format(*n).to_owned()).len() as i64).sum()
        });
        bench.case(name, "std", count, || all.iter().map(|n| black_box(n.to_string()).len() as i64).sum());
    }
    for (name, all) in [("float.parse", &shorts), ("float.parse.long", &longs)] {
        bench.case(name, "fast-float2", count, || {
            all.iter().filter_map(|t| fast_float2::parse::<f64, _>(t).ok()).sum::<f64>().to_bits() as i64
        });
        bench.case(name, "std", count, || {
            all.iter().filter_map(|t| t.parse::<f64>().ok()).sum::<f64>().to_bits() as i64
        });
    }
    for (name, all) in [("float.str", &floats), ("float.str.long", &thirds)] {
        bench.case(name, "zmij", count, || {
            all.iter().map(|x| black_box(zmij::Buffer::new().format(*x).to_owned()).len() as i64).sum()
        });
    }
    bench.case("float.fixed", "std", count, || {
        thirds.iter().map(|x| black_box(format!("{x:.2}")).len() as i64).sum()
    });
    let mut sum = |name: &str, by: fn(f64) -> f64| {
        bench.case(name, "std", count, || thirds.iter().map(|x| by(x / 100_000.0)).sum::<f64>() as i64);
    };
    sum("float.exp", f64::exp);
    sum("float.ln", |x| (x + 0.001).ln());
    sum("float.sin", f64::sin);
    sum("float.pow", |x| (x + 0.001).powf(1.7));
}
