use std::collections::HashMap;

struct Order {
    id: i64,
    customer: i64,
    total: i64,
    paid: bool,
}

fn main() {
    let mut orders: Vec<Order> = (0..500_000)
        .map(|i| Order { id: i, customer: i * 31 % 1009, total: i * 7919 % 10_000, paid: false })
        .collect();
    let mut due: HashMap<i64, i64> = HashMap::new();
    for round in 0..10 {
        for order in &mut orders {
            if !order.paid && (order.total + round) % 7 == 0 {
                order.paid = true;
            }
            if !order.paid {
                *due.entry(order.customer).or_insert(0) += order.total;
            }
        }
    }
    orders.sort_by_key(|order| (order.customer, order.total, order.id));
    let mut sum = 0;
    for (i, order) in orders.iter().enumerate() {
        if i % 1000 == 0 {
            sum = (sum * 31 + order.id) % 1_000_000_007;
        }
    }
    println!("{sum} {} {}", due.len(), due.get(&7).copied().unwrap_or(0));
}
