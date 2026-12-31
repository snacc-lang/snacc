fn main() {
    let mut length = 0;
    let mut sum: i64 = 0;
    for i in 0..1_000_000i64 {
        let line = format!("{i} {} {:?}", i * 7919 - 500_000, i as f64 / 8.0);
        length += line.len();
        sum = (sum * 31 + i64::from(line.as_bytes()[line.len() - 1])) % 1_000_000_007;
    }
    println!("{length} {sum}");
}
