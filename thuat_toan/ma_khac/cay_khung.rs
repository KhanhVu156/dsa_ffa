use std::cmp::Reverse;
use std::collections::BinaryHeap;

type Canh = (usize, usize, u32);

fn prim(n: usize, canh: &[Canh]) -> u32 {
    let mut ke = vec![vec![]; n];
    for &(u, v, w) in canh {
        ke[u].push((w, v));
        ke[v].push((w, u));
    }
    let mut trong_cay = vec![false; n];
    let mut pq = BinaryHeap::from([Reverse((0, 0))]);
    let mut tong = 0;
    while let Some(Reverse((w, u))) = pq.pop() {
        if trong_cay[u] {
            continue;
        }
        trong_cay[u] = true;
        tong += w;
        for &(w, v) in &ke[u] {
            if !trong_cay[v] {
                pq.push(Reverse((w, v)));
            }
        }
    }
    tong
}

fn goc(cha: &mut [usize], x: usize) -> usize {
    if cha[x] != x {
        cha[x] = goc(cha, cha[x]);
    }
    cha[x]
}

fn kruskal(n: usize, canh: &[Canh]) -> Vec<Canh> {
    let mut sap = canh.to_vec();
    sap.sort_by_key(|c| c.2);
    let mut cha: Vec<usize> = (0..n).collect();
    let mut chon = vec![];
    for (u, v, w) in sap {
        let (a, b) = (goc(&mut cha, u), goc(&mut cha, v));
        if a != b {
            cha[a] = b;
            chon.push((u, v, w));
        }
    }
    chon
}

fn main() {
    let canh = [
        (0, 1, 4), (0, 2, 8), (1, 2, 11), (1, 3, 8), (2, 4, 7), (2, 5, 1), (3, 4, 2),
        (3, 6, 7), (3, 7, 4), (4, 5, 6), (4, 7, 9), (5, 7, 2), (6, 7, 14),
    ];
    let chon = kruskal(8, &canh);
    println!("{} {}", prim(8, &canh), chon.iter().map(|c| c.2).sum::<u32>());
    for (u, v, w) in chon {
        println!("{} {} {}", u, v, w);
    }
}
