fn main() {
    let mut seed: i64 = 11;
    let mut bytes = Vec::new();
    for _ in 0..4_000_000 {
        seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648;
        bytes.push((97 + seed / 65_536 % 16) as u8);
    }
    let text = String::from_utf8(bytes).unwrap();
    let mut sum = 0;
    for needle in ["a", "ab", "hello", "pppp", "abcdefgh", "cafebabecafebabe", "zzz"] {
        for _ in 0..4 {
            sum += text.matches(needle).count();
            let mut from = 0;
            while let Some(found) = text[from..].find(needle) {
                let at = from + found;
                sum += at % 7;
                from = at + 1;
            }
        }
    }
    println!("{sum}");
}
