fn sort(xs: &mut [i64], from: usize, to: usize) {
    if to - from < 2 {
        return;
    }
    let middle = xs[(from + to) / 2];
    let mut low = from;
    let mut high = to as isize - 1;
    while low as isize <= high {
        while xs[low] < middle {
            low += 1;
        }
        while xs[high as usize] > middle {
            high -= 1;
        }
        if low as isize <= high {
            xs.swap(low, high as usize);
            low += 1;
            high -= 1;
        }
    }
    sort(xs, from, (high + 1) as usize);
    sort(xs, low, to);
}

fn main() {
    let size = 3_000_000;
    let mut seed: i64 = 42;
    let mut xs = Vec::new();
    for _ in 0..size {
        seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648;
        xs.push(seed);
    }
    sort(&mut xs, 0, size);
    let mut sum = 0;
    for x in &xs {
        sum = (sum * 31 + x) % 1_000_000_007;
    }
    println!("{sum}");
}
