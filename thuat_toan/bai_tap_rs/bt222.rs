use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

type Tree = Option<Box<Node>>;
struct Node {
    value: i64,
    left: Tree,
    right: Tree,
}

fn insert(tree: &mut Tree, value: i64) {
    match tree {
        None => *tree = Some(Box::new(Node { value, left: None, right: None })),
        Some(n) => insert(if value < n.value { &mut n.left } else { &mut n.right }, value),
    }
}

fn walk(tree: &Tree, orders: &mut [Vec<i64>; 3]) {
    if let Some(n) = tree {
        orders[1].push(n.value);
        walk(&n.left, orders);
        orders[0].push(n.value);
        walk(&n.right, orders);
        orders[2].push(n.value);
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut tree = None;
    for x in v {
        insert(&mut tree, x);
    }
    let mut orders = [const { Vec::new() }; 3]; // in-order, pre-order, post-order
    walk(&tree, &mut orders);
    for order in orders {
        println!("{}", join(&order));
    }
}
