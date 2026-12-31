fn entry(i: usize, j: usize) -> f64 {
    1.0 / (((i + j) * (i + j + 1) / 2 + i + 1) as f64)
}

fn times(v: &[f64], flipped: bool) -> Vec<f64> {
    (0..v.len())
        .map(|i| {
            let mut sum = 0.0;
            for (j, x) in v.iter().enumerate() {
                sum += x * if flipped { entry(j, i) } else { entry(i, j) };
            }
            sum
        })
        .collect()
}

fn twice(v: &[f64]) -> Vec<f64> {
    times(&times(v, false), true)
}

fn main() {
    let mut u = vec![1.0; 2000];
    let mut v = Vec::new();
    for _ in 0..10 {
        v = twice(&u);
        u = twice(&v);
    }
    let (mut across, mut along) = (0.0, 0.0);
    for (a, b) in u.iter().zip(&v) {
        across += a * b;
        along += b * b;
    }
    println!("{}", ((across / along).sqrt() * 1_000_000_000.0) as i64);
}
