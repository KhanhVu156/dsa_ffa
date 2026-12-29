use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0];
    let (mut next, mut waiting) = (vec![Vec::new(); n + 1], vec![0; n + 1]);
    for e in v[2..].chunks_exact(2) {
        next[e[0]].push(e[1]);
        waiting[e[1]] += 1;
    }
    let mut ready: BinaryHeap<_> = (1..=n).filter(|&u| waiting[u] == 0).map(Reverse).collect();
    let mut out = Vec::new();
    while let Some(Reverse(u)) = ready.pop() {
        out.push(u);
        for &w in &next[u] {
            waiting[w] -= 1;
            if waiting[w] == 0 {
                ready.push(Reverse(w));
            }
        }
    }
    println!("{}", if out.len() == n { join(&out) } else { "VONG".into() });
}
