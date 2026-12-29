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

fn path(mut tree: &Tree, x: i64) -> Vec<i64> {
    let mut out = Vec::new();
    while let Some(n) = tree {
        out.push(n.value);
        if n.value == x {
            break;
        }
        tree = if x < n.value { &n.left } else { &n.right };
    }
    out
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (values, ends) = v.split_at(v.len() - 2);
    let mut tree = None;
    for &x in values {
        insert(&mut tree, x);
    }
    let (a, b) = (path(&tree, ends[0]), path(&tree, ends[1]));
    let shared = a.iter().zip(&b).take_while(|(x, y)| x == y).count();
    let out: Vec<&i64> = a[shared - 1..].iter().rev().chain(&b[shared..]).collect();
    println!("{}", join(&out));
}
