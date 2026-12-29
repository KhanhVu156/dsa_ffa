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

fn level(tree: &Tree, depth: i64, out: &mut Vec<i64>) {
    let Some(n) = tree else { return };
    if depth == 0 {
        return out.push(n.value);
    }
    level(&n.left, depth - 1, out);
    level(&n.right, depth - 1, out);
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (depth, values) = v.split_last().unwrap();
    let mut tree = None;
    for &x in values {
        insert(&mut tree, x);
    }
    let mut out = Vec::new();
    level(&tree, *depth, &mut out);
    println!("{}", if out.is_empty() { "RONG".into() } else { join(&out) });
    println!("{}", out.iter().sum::<i64>());
}
