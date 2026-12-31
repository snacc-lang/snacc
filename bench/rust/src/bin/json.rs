use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize)]
struct Item {
    id: i64,
    name: String,
    tags: Vec<String>,
    price: f64,
    active: bool,
}

fn main() -> serde_json::Result<()> {
    let items: Vec<Item> = (0..5000)
        .map(|i| Item {
            id: i,
            name: format!("item number {i}"),
            tags: vec!["new".into(), format!("sale \"{}\"", i % 10)],
            price: i as f64 / 4.0,
            active: i % 3 == 0,
        })
        .collect();
    let mut length = 0;
    let mut sum = 0;
    for _ in 0..20 {
        let text = serde_json::to_string(&items)?;
        length += text.len();
        let back: Vec<Item> = serde_json::from_str(&text)?;
        for item in &back {
            if item.active {
                sum += item.id + item.name.len() as i64 + item.tags[1].len() as i64;
            }
        }
    }
    println!("{length} {sum}");
    Ok(())
}
