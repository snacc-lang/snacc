fn flips(start: &[usize]) -> i64 {
    let mut order = start.to_vec();
    let mut count = 0;
    while order[0] != 0 {
        let end = order[0];
        order[..=end].reverse();
        count += 1;
    }
    count
}

fn main() {
    let size = 11;
    let mut order: Vec<usize> = (0..size).collect();
    let mut turns = vec![0; size];
    let (mut most, mut sum, mut even) = (0, 0, true);
    let mut at = size;
    loop {
        while at > 1 {
            turns[at - 1] = at;
            at -= 1;
        }
        let count = flips(&order);
        most = most.max(count);
        sum += if even { count } else { -count };
        even = !even;
        loop {
            if at == size {
                println!("{sum} {most}");
                return;
            }
            order[..=at].rotate_left(1);
            turns[at] -= 1;
            if turns[at] > 0 {
                break;
            }
            at += 1;
        }
    }
}
