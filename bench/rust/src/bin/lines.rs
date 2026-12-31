use std::io::BufRead;

fn main() -> std::io::Result<()> {
    let (mut count, mut titles, mut length, mut marked) = (0, 0, 0, 0);
    for line in std::io::stdin().lock().lines() {
        let line = line?;
        count += 1;
        length += line.len();
        if line.starts_with('>') {
            titles += 1;
        }
        if line.contains("GGTA") {
            marked += 1;
        }
    }
    println!("{count} {titles} {length} {marked}");
    Ok(())
}
