use std::io;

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

fn depth(tree: &Tree, x: i64) -> Option<u32> {
    let n = tree.as_ref()?;
    if n.value == x {
        return Some(0);
    }
    Some(1 + depth(if x < n.value { &n.left } else { &n.right }, x)?)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (x, values) = v.split_last().unwrap();
    let mut tree = None;
    for &y in values {
        insert(&mut tree, y);
    }
    match depth(&tree, *x) {
        Some(d) => println!("{d}"),
        None => println!("KHONG CO"),
    }
}
