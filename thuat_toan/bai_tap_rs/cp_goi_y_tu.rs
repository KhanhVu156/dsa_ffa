use std::io;

#[derive(Default)]
struct Node<'a> {
    count: usize,
    first: Option<&'a str>,
    next: [Option<Box<Node<'a>>>; 26],
}

fn slot(c: u8) -> usize {
    usize::from(c - b'a')
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let mut root = Node::default();
    for word in it.by_ref().take(n) {
        let mut node = &mut root;
        for c in word.bytes() {
            node = node.next[slot(c)].get_or_insert_default();
            node.count += 1;
            node.first = Some(node.first.map_or(word, |old| old.min(word)));
        }
    }
    for prefix in it.skip(1) {
        let end = prefix.bytes().try_fold(&root, |node, c| node.next[slot(c)].as_deref());
        match end {
            Some(node) => println!("{} {}", node.count, node.first.unwrap_or("-")),
            None => println!("0 -"),
        }
    }
}
