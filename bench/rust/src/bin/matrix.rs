fn main() {
    let size = 300;
    let (mut a, mut b, mut c) = (Vec::new(), Vec::new(), Vec::new());
    for i in 0..size * size {
        a.push((i % 7) as i64);
        b.push((i % 11) as i64);
        c.push(0i64);
    }
    for i in 0..size {
        for j in 0..size {
            let mut sum = 0;
            for k in 0..size {
                sum += a[i * size + k] * b[k * size + j];
            }
            c[i * size + j] = sum;
        }
    }
    let mut trace = 0;
    for i in 0..size {
        trace += c[i * size + i];
    }
    println!("{trace}");
}
