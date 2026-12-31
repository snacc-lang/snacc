use std::collections::HashMap;

fn main() {
    let stems = ["the", "of", "and", "to", "in", "compiler", "value", "list", "borrow", "owner"];
    let mut seed: i64 = 7;
    let mut pieces = Vec::new();
    for _ in 0..1_000_000 {
        seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648;
        pieces.push(format!("{}{}", stems[(seed / 65_536 % 10) as usize], seed / 1024 % 3000));
    }
    let text = pieces.join(" ");
    let mut counts: HashMap<&str, i64> = HashMap::new();
    for _ in 0..3 {
        for word in text.split_whitespace() {
            *counts.entry(word).or_insert(0) += 1;
        }
    }
    let mut found: Vec<_> = counts.into_iter().collect();
    found.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(b.0)));
    for (word, count) in found.iter().take(10) {
        println!("{word} {count}");
    }
    println!("{} {}", found.len(), text.len());
}
