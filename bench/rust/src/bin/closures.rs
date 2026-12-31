fn main() {
    let numbers: Vec<i64> = (0..1_000_000).map(|i| i * 7919 % 1009).collect();
    let mut total: i64 = 0;
    for round in 0..50 {
        let low = round % 10;
        total += numbers
            .iter()
            .filter(|&&n| n > low)
            .map(|n| n * 3 + round)
            .filter(|n| n % 2 == 0)
            .sum::<i64>();
        total += numbers.iter().filter(|&&n| n % 10 == low).count() as i64;
        total += numbers.iter().fold(0, |most, n| if n + low > most { n + low } else { most });
    }
    println!("{total}");
}
