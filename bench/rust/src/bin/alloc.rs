fn main() {
    let mut kept: Vec<Vec<String>> = (0..1000).map(|_| Vec::new()).collect();
    let mut sum = 0;
    for i in 0..300_000 {
        let parts: Vec<String> =
            (0..i % 13).map(|j| format!("{j}:{}", "x".repeat(i * 7 % 41))).collect();
        for part in &parts {
            sum += part.len();
        }
        kept[i * 31 % 1000] = parts;
    }
    for one in &kept {
        sum += one.len();
    }
    println!("{sum}");
}
