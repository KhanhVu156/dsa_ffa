use std::io;

struct Node {
    value: i64,
    left: Tree,
    right: Tree,
}

type Tree = Option<Box<Node>>;

fn insert(root: &mut Tree, value: i64) {
    todo!()
}

fn in_order(tree: &Tree, out: &mut Vec<String>) {
    todo!()
}

fn height(tree: &Tree) -> usize {
    todo!()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut root = None;
    for x in input.split_whitespace().skip(1) {
        insert(&mut root, x.parse().unwrap());
    }
    let mut out = Vec::new();
    in_order(&root, &mut out);
    println!("{}\n{}", out.join(" "), height(&root));
}
