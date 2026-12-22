use std::cmp::Reverse;
use std::collections::BinaryHeap;

fn dijkstra(ke: &[Vec<(usize, u32)>], s: usize) -> (Vec<u32>, Vec<Option<usize>>) {
    let mut d = vec![u32::MAX; ke.len()];
    let mut cha = vec![None; ke.len()];
    let mut pq = BinaryHeap::from([Reverse((0, s))]);
    d[s] = 0;
    while let Some(Reverse((du, u))) = pq.pop() {
        if du > d[u] {
            continue;
        }
        for &(v, w) in &ke[u] {
            if du + w < d[v] {
                d[v] = du + w;
                cha[v] = Some(u);
                pq.push(Reverse((d[v], v)));
            }
        }
    }
    (d, cha)
}

fn main() {
    let canh = [
        (0, 1, 4), (0, 2, 8), (1, 2, 11), (1, 3, 8), (2, 4, 7), (2, 5, 1), (3, 4, 2),
        (3, 6, 7), (3, 7, 4), (4, 5, 6), (4, 7, 9), (5, 7, 2), (6, 7, 14),
    ];
    let mut ke = vec![vec![]; 8];
    for (u, v, w) in canh {
        ke[u].push((v, w));
        ke[v].push((u, w));
    }
    let (d, cha) = dijkstra(&ke, 0);
    println!("{:?}", d);

    let mut duong = vec![6];
    while let Some(u) = cha[*duong.last().unwrap()] {
        duong.push(u);
    }
    duong.reverse();
    println!("{:?}", duong);
}
