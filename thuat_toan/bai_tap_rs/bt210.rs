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
    let mut head = None;
    for &value in v.iter().rev() {
        head = Some(Box::new(Node { value, next: head }));
    }
    let mut back = None;
    while let Some(mut node) = head {
        head = node.next;
        node.next = back;
        back = Some(node);
    }
    let mut out = Vec::new();
    let mut node = &back;
    while let Some(n) = node {
        out.push(n.value);
        node = &n.next;
    }
    println!("{}\n{}", join(&out), out.iter().max().unwrap());
}
