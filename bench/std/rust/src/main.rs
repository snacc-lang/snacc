//! The work of `bench/std/table` in Rust: for each case the best crate there is, or several of
//! which the quickest counts. Prints both sides, the one that is furthest behind first.

mod bench;
mod formats;
mod keys;
mod numbers;
mod sums;
mod tables;
mod texts;

fn main() {
    let mut args = std::env::args().skip(1);
    let (Some(inputs), Some(ours)) = (args.next(), args.next()) else {
        eprintln!("usage: peer INPUTS OURS [ONLY]");
        std::process::exit(2);
    };
    let ours = std::fs::read_to_string(ours).expect("what the program in snacc wrote");
    let mut bench = bench::Bench::new(&ours, inputs, args.next().unwrap_or_default());
    numbers::all(&mut bench);
    tables::all(&mut bench);
    sums::all(&mut bench);
    keys::all(&mut bench);
    texts::all(&mut bench);
    formats::all(&mut bench);
    bench.print();
}
