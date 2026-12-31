use std::collections::HashMap;
use std::io::Read;

fn third(text: &str) -> String {
    let (_, from) = text.split_once(">THREE").unwrap_or(("", ""));
    from.lines().skip(1).collect::<String>().to_uppercase()
}

fn counted(dna: &str, size: usize) -> HashMap<&str, i64> {
    let mut counts = HashMap::new();
    for at in 0..dna.len() - size + 1 {
        *counts.entry(&dna[at..at + size]).or_insert(0) += 1;
    }
    counts
}

fn main() -> std::io::Result<()> {
    let mut text = String::new();
    std::io::stdin().read_to_string(&mut text)?;
    let dna = third(&text);
    for size in [1, 2] {
        let mut found: Vec<_> = counted(&dna, size).into_iter().collect();
        found.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(b.0)));
        for (piece, count) in &found {
            println!("{piece} {count}");
        }
    }
    for piece in ["GGT", "GGTA", "GGTATT", "GGTATTTTAATT", "GGTATTTTAATTTATAGT"] {
        println!("{} {piece}", counted(&dna, piece.len()).get(piece).copied().unwrap_or(0));
    }
    Ok(())
}
