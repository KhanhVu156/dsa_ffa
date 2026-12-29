use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::io;

fn shortest(next: &[Vec<(usize, u64)>], start: usize) -> Vec<Option<u64>> {
    let mut dist = vec![None; next.len()];
    dist[start] = Some(0);
    let mut heap = BinaryHeap::from([Reverse((0, start))]);
    while let Some(Reverse((d, u))) = heap.pop() {
        if dist[u] != Some(d) {
            continue; // stale entry
        }
        for &(v, w) in &next[u] {
            let nd = d + w;
            if dist[v].is_none_or(|old| nd < old) {
                dist[v] = Some(nd);
                heap.push(Reverse((nd, v)));
            }
        }
    }
    dist
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut next = vec![Vec::new(); v[0]];
    for e in v[2..].chunks_exact(3) {
        next[e[0] - 1].push((e[1] - 1, e[2] as u64));
    }
    let out: Vec<String> =
        shortest(&next, 0).iter().map(|d| d.map_or("-1".into(), |d| d.to_string())).collect();
    println!("{}", out.join(" "));
}
