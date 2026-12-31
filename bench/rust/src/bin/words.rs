fn hash(word: &str) -> usize {
    word.bytes().fold(7, |out, c| (out * 31 + usize::from(c)) & 0xFFFFFF)
}

fn main() {
    let slots = 65_536;
    let mut heads = vec![usize::MAX; slots];
    let mut words: Vec<String> = Vec::new();
    let mut after = Vec::new();
    let mut found = 0;
    for i in 0..1_000_000 {
        let word = format!("word{}", (i * 7) % 40_000);
        let slot = hash(&word) % slots;
        let mut at = heads[slot];
        while at != usize::MAX && words[at] != word {
            at = after[at];
        }
        if at != usize::MAX {
            found += 1;
        } else {
            after.push(heads[slot]);
            heads[slot] = words.len();
            words.push(word);
        }
    }
    println!("{found} {}", words.len());
}
