use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

struct Node {
    value: i64,
    next: Option<Box<Node>>,
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (x, values) = v.split_last().unwrap();
    let mut head = None;
    for &value in values.iter().rev() {
        head = Some(Box::new(Node { value, next: head }));
    }
    // link points at the field that holds the next node, so the first node needs no special case.
    let mut link = &mut head;
    while let Some(node) = link.take() {
        if node.value == *x {
            *link = node.next;
        } else {
            link = &mut link.insert(node).next;
        }
    }
    let mut out = Vec::new();
    let mut node = &head;
    while let Some(n) = node {
        out.push(n.value);
        node = &n.next;
    }
    println!("{}", if out.is_empty() { "RONG".into() } else { join(&out) });
}
