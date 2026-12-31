fn row(id: usize, name: &str) -> String {
    format!("<tr><td>{id}</td><td>{name}</td></tr>")
}

fn main() {
    let names = ["ada", "grace & co", "linus", "barbara <b>", "ken"];
    let mut length = 0;
    let mut escaped = 0;
    for _ in 0..20 {
        let mut rows = Vec::new();
        for i in 0..10_000 {
            let name = names[i % names.len()].replace('&', "&amp;").replace('<', "&lt;");
            rows.push(row(i, &name));
        }
        let page = rows.join("\n");
        length += page.len();
        escaped += page.matches("&amp;").count();
    }
    println!("{length} {escaped}");
}
