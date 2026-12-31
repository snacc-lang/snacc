fn main() {
    let size = 20_000_000;
    let mut composite = Vec::new();
    for _ in 0..size {
        composite.push(0u8);
    }
    let mut count = 0;
    for i in 2..size {
        if composite[i] == 0 {
            count += 1;
            let mut j = i * i;
            while j < size {
                composite[j] = 1;
                j += i;
            }
        }
    }
    println!("{count}");
}
