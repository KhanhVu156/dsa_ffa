use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut next = vec![Vec::new(); v[0] + 1];
    for e in v[3..].chunks_exact(3) {
        next[e[0]].push((e[1], e[2]));
        next[e[1]].push((e[0], e[2]));
    }
    let mut dist: Vec<Option<usize>> = vec![None; v[0] + 1];
    let mut heap = BinaryHeap::from([Reverse((0, v[2]))]);
    while let Some(Reverse((d, u))) = heap.pop() {
        if dist[u].is_some() {
            continue;
        } // already final
        dist[u] = Some(d);
        for &(w, c) in &next[u] {
            if dist[w].is_none() {
                heap.push(Reverse((d + c, w)));
            }
        }
    }
    let out: Vec<String> = dist[1..].iter().map(|d| d.map_or("-1".into(), |d| d.to_string())).collect();
    println!("{}", out.join(" "));
}
