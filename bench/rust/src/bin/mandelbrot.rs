fn inside(cr: f64, ci: f64) -> bool {
    let (mut x, mut y) = (0.0, 0.0);
    for _ in 0..50 {
        let xx = x * x;
        let yy = y * y;
        if xx + yy > 4.0 {
            return false;
        }
        y = 2.0 * x * y + ci;
        x = xx - yy + cr;
    }
    true
}

fn main() {
    let size = 2400;
    let mut bitmap = Vec::new();
    for row in 0..size {
        let ci = 2.0 * row as f64 / size as f64 - 1.0;
        let mut byte = 0u32;
        for column in 0..size {
            let cr = 2.0 * column as f64 / size as f64 - 1.5;
            byte = byte * 2 + u32::from(inside(cr, ci));
            if column % 8 == 7 {
                bitmap.push(byte as u8);
                byte = 0;
            }
        }
    }
    let mut sum = 0i64;
    for &byte in &bitmap {
        sum = (sum * 31 + i64::from(byte)) % 1_000_000_007;
    }
    println!("{} {sum}", bitmap.len());
}
