use crate::bench::{Bench, Dice};
use hashbrown::HashMap;
use std::collections::{BTreeMap, BinaryHeap};
use std::hint::black_box;

pub fn all(bench: &mut Bench) {
    maps(bench);
    trees(bench);
    sorting(bench);
    plain(bench);
}

const ASKED: usize = 10_000;

fn maps(bench: &mut Bench) {
    for size in [10, 1000, 10_000, 1_000_000] {
        let mut dice = Dice::new();
        let keys = dice.ints(size);
        let others = dice.ints(ASKED);
        let hits: Vec<i64> = dice.places(ASKED, size as u64).into_iter().map(|i| keys[i]).collect();
        let map: HashMap<i64, i64> = keys.iter().enumerate().map(|(i, k)| (*k, i as i64)).collect();
        bench.case(format!("map.int.hit.{size}"), "hashbrown", ASKED, || {
            hits.iter().filter_map(|k| map.get(k)).sum()
        });
        bench.case(format!("map.int.miss.{size}"), "hashbrown", ASKED, || {
            others.iter().filter(|k| map.contains_key(*k)).count() as i64
        });
        bench.case(format!("map.int.insert.{size}"), "hashbrown", size, || {
            let mut out: HashMap<i64, i64> = HashMap::new();
            for key in &keys {
                out.insert(*key, 1);
            }
            out.len() as i64
        });
        bench.case(format!("map.int.walk.{size}"), "hashbrown", size, || {
            map.iter().fold(0i64, |sum, (k, n)| sum.wrapping_add(k.wrapping_add(*n)))
        });
        bench.case(format!("map.int.remove.{size}"), "hashbrown", size, || {
            let mut out = map.clone();
            keys.iter().filter_map(|k| out.remove(k)).sum::<i64>() + out.len() as i64
        });
        if size > 10_000 {
            continue;
        }
        let names: Vec<String> = keys.iter().map(|n| format!("key {}", n & 0xFFFFFF)).collect();
        let absent: Vec<String> = others.iter().map(|n| format!("kex {}", n & 0xFFFFFF)).collect();
        let said: Vec<String> =
            dice.places(ASKED, size as u64).into_iter().map(|i| names[i].clone()).collect();
        let texts: HashMap<String, i64> = names.iter().enumerate().map(|(i, k)| (k.clone(), i as i64)).collect();
        bench.case(format!("map.str.hit.{size}"), "hashbrown", ASKED, || {
            said.iter().filter_map(|k| texts.get(k)).sum()
        });
        bench.case(format!("map.str.miss.{size}"), "hashbrown", ASKED, || {
            absent.iter().filter(|k| texts.contains_key(*k)).count() as i64
        });
        bench.case(format!("map.str.insert.{size}"), "hashbrown", size, || {
            let mut out: HashMap<String, i64> = HashMap::new();
            for key in &names {
                out.insert(key.clone(), 1);
            }
            out.len() as i64
        });
    }
}

fn trees(bench: &mut Bench) {
    for size in [10, 1000, 100_000] {
        let keys = Dice::new().ints(size);
        let tree: BTreeMap<i64, i64> = keys.iter().enumerate().map(|(i, k)| (*k, i as i64)).collect();
        bench.case(format!("tree.insert.{size}"), "std", size, || {
            let mut out = BTreeMap::new();
            for key in &keys {
                out.insert(*key, 1i64);
            }
            out.len() as i64
        });
        bench.case(format!("tree.get.{size}"), "std", size, || keys.iter().filter_map(|k| tree.get(k)).sum());
        bench.case(format!("tree.walk.{size}"), "std", size, || {
            tree.iter().fold(0i64, |sum, (k, n)| sum.wrapping_add(k.wrapping_add(*n)))
        });
        bench.case(format!("tree.remove.{size}"), "std", size, || {
            let mut out = tree.clone();
            keys.iter().filter_map(|k| out.remove(k)).sum()
        });
        bench.case(format!("heap.{size}"), "std", size, || {
            let mut out = BinaryHeap::new();
            for key in &keys {
                out.push(std::cmp::Reverse(*key));
            }
            let mut sum = 0i64;
            while let Some(n) = out.pop() {
                sum = sum.wrapping_mul(3).wrapping_add(n.0);
            }
            sum
        });
    }
}

fn ends(all: &[i64]) -> i64 {
    all[0].wrapping_add(all[all.len() / 2].wrapping_mul(3)).wrapping_add(all[all.len() - 1].wrapping_mul(5))
}

fn each<T: Clone>(all: &[Vec<T>], sort: impl Fn(&mut Vec<T>), of: impl Fn(&[T]) -> i64) -> i64 {
    all.iter().fold(0i64, |sum, one| {
        let mut one = one.clone();
        sort(&mut one);
        sum.wrapping_add(of(&one))
    })
}

fn sorting(bench: &mut Bench) {
    for size in [5usize, 20, 100, 1000, 10_000, 1_000_000] {
        let mut dice = Dice::new();
        let times = if size < 10_000 { 10_000 / size } else { 1 };
        let lists: Vec<Vec<i64>> = (0..times).map(|_| dice.ints(size)).collect();
        let (count, middle) = (times * size, size / 2);
        let name = format!("sort.int.{size}");
        bench.case(&name, "ipnsort", count, || each(&lists, |l| l.sort_unstable(), ends));
        bench.case(&name, "driftsort", count, || each(&lists, |l| l.sort(), ends));
        bench.case(&name, "radsort", count, || each(&lists, |l| radsort::sort(l), ends));
        bench.case(format!("sort.by.{size}"), "driftsort", count, || {
            each(&lists, |l| l.sort_by(|a, b| b.cmp(a)), ends)
        });
        if size > 10_000 {
            continue;
        }
        let pairs: Vec<Vec<(i64, i64)>> =
            lists.iter().map(|one| one.iter().map(|n| (n & 0xFFFF, *n)).collect()).collect();
        bench.case(format!("sort.pair.{size}"), "driftsort", count, || {
            each(&pairs, |l| l.sort(), |l| l[middle].0.wrapping_add(l[middle].1))
        });
        let words: Vec<Vec<String>> =
            lists.iter().map(|one| one.iter().map(|n| format!("item {}", n & 0xFFFFF)).collect()).collect();
        // The list in snacc holds its texts by count, so the copy of this one is of references.
        let views: Vec<Vec<&str>> = words.iter().map(|one| one.iter().map(|s| s.as_str()).collect()).collect();
        bench.case(format!("sort.str.{size}"), "driftsort", count, || {
            each(&views, |l| l.sort(), |l| i64::from(l[middle].as_bytes()[6]))
        });
        let floats: Vec<Vec<f64>> =
            lists.iter().map(|one| one.iter().map(|n| (n >> 10) as f64 / 1024.0).collect()).collect();
        let name = format!("sort.float.{size}");
        bench.case(&name, "ipnsort", count, || {
            each(&floats, |l| l.sort_unstable_by(f64::total_cmp), |l| l[middle] as i64)
        });
        bench.case(&name, "radsort", count, || each(&floats, |l| radsort::sort(l), |l| l[middle] as i64));
    }
    let mut dice = Dice::new();
    let mut nearly = dice.ints(100_000);
    nearly.sort();
    for i in 0..100 {
        nearly.swap(i * 997, i * 991 + 7);
    }
    let nearly = [nearly];
    let few = [dice.places(100_000, 16).into_iter().map(|n| n as i64).collect::<Vec<_>>()];
    for (name, all) in [("sort.nearly", &nearly), ("sort.few", &few)] {
        bench.case(name, "ipnsort", 100_000, || each(all, |l| l.sort_unstable(), ends));
        bench.case(name, "driftsort", 100_000, || each(all, |l| l.sort(), ends));
        bench.case(name, "radsort", 100_000, || each(all, |l| radsort::sort(l), ends));
    }
    let narrow = [dice.places(100_000, 0x7FFF_FFFF).into_iter().map(|n| n as u32).collect::<Vec<_>>()];
    bench.case("sort.u32", "ipnsort", 100_000, || each(&narrow, |l| l.sort_unstable(), |l| i64::from(l[50_000])));
    bench.case("sort.u32", "radsort", 100_000, || each(&narrow, |l| radsort::sort(l), |l| i64::from(l[50_000])));
}

fn plain(bench: &mut Bench) {
    const SIZE: usize = 65_536;
    let ints: Vec<i64> = Dice::new().places(SIZE, 1_000_000).into_iter().map(|n| n as i64).collect();
    let bytes: Vec<u8> = ints.iter().map(|n| (n % 200) as u8).collect();
    let (ints, bytes) = (black_box(ints), black_box(bytes));
    bench.case("list.push", "std", SIZE, || {
        let mut out = Vec::new();
        for i in 0..SIZE {
            out.push(black_box(i));
        }
        black_box(out).len() as i64
    });
    bench.case("list.push.10", "std", SIZE, || {
        (0..SIZE / 10)
            .map(|_| {
                let mut out = Vec::new();
                for i in 0..10 {
                    out.push(black_box(i));
                }
                black_box(out).len() as i64
            })
            .sum()
    });
    bench.case("list.sum", "std", SIZE, || ints.iter().sum());
    bench.case("list.max", "std", SIZE, || ints.iter().max().copied().unwrap_or(0));
    bench.case("list.has", "std", SIZE, || i64::from(ints.contains(&-1)));
    bench.case("list.map", "std", SIZE, || black_box(ints.iter().map(|n| n + 1).collect::<Vec<_>>())[SIZE - 1]);
    bench.case("list.filter", "std", SIZE, || {
        black_box(ints.iter().copied().filter(|n| n % 2 == 0).collect::<Vec<_>>())[9]
    });
    bench.case("list.reversed", "std", SIZE, || {
        i64::from(black_box(bytes.iter().rev().copied().collect::<Vec<_>>())[0])
    });
    bench.case("list.count", "bytecount", SIZE, || bytecount::count(&bytes, 7) as i64);
    bench.case("list.copy", "std", SIZE, || i64::from(black_box(bytes.clone())[SIZE - 1]));
}
