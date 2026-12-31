fn main() {
    let mut seed: i64 = 3;
    let mut lines = Vec::new();
    for i in 0..200_000 {
        seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648;
        lines.push(format!("{i},{seed},{},{}.{}", -seed % 100_000, seed % 1000, seed % 97));
    }
    let text = lines.join("\n");
    let mut sum: i64 = 0;
    let mut parts = 0.0;
    for _ in 0..3 {
        for line in text.lines() {
            let mut fields = line.split(',');
            for field in fields.by_ref().take(3) {
                sum += field.parse::<i64>().unwrap_or(0);
            }
            parts += fields.next().and_then(|f| f.parse::<f64>().ok()).unwrap_or(0.0);
        }
    }
    println!("{sum} {} {}", parts as i64, text.len());
}
