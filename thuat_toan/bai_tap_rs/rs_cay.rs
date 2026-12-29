use std::io;

struct Node {
    value: i64,
    left: Tree,
    right: Tree,
}

type Tree = Option<Box<Node>>;

fn insert(root: &mut Tree, value: i64) {
    let mut cur = root;
    while let Some(node) = cur {
        if value == node.value {
            return;
        }
        cur = if value < node.value { &mut node.left } else { &mut node.right };
    }
    *cur = Some(Box::new(Node { value, left: None, right: None }));
}

fn in_order(tree: &Tree, out: &mut Vec<String>) {
    if let Some(node) = tree {
        in_order(&node.left, out);
        out.push(node.value.to_string());
        in_order(&node.right, out);
    }
}

fn height(tree: &Tree) -> usize {
    match tree {
        None => 0,
        Some(node) => 1 + height(&node.left).max(height(&node.right)),
    }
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
