fn main() {
    let mut seed: i64 = 42;
    let mut numbers = Vec::new();
    for _ in 0..3_000_000 {
        seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648;
        numbers.push(seed);
    }
    let mut words = Vec::new();
    for i in 0..400_000 {
        words.push(format!("w{}-{}", numbers[i] % 1_000_000, i % 97));
    }
    numbers.sort();
    words.sort();
    let mut sum = 0;
    for n in &numbers {
        sum = (sum * 31 + n) % 1_000_000_007;
    }
    let mut length = 0;
    for i in 0..1000 {
        length = (length * 31 + words[i * 400].len()) % 1_000_000_007;
    }
    println!("{sum} {length} {} {}", words[0], words[words.len() - 1]);
}
