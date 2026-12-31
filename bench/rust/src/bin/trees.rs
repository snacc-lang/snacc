enum Tree {
    Leaf,
    Node(Box<Tree>, Box<Tree>),
}

fn grown(depth: u32) -> Tree {
    if depth == 0 {
        Tree::Leaf
    } else {
        Tree::Node(Box::new(grown(depth - 1)), Box::new(grown(depth - 1)))
    }
}

fn count(tree: &Tree) -> i64 {
    match tree {
        Tree::Leaf => 1,
        Tree::Node(left, right) => count(left) + count(right) + 1,
    }
}

fn main() {
    let mut sum = 0;
    for _ in 0..60 {
        let tree = grown(16);
        sum += count(&tree);
    }
    println!("{sum}");
}
