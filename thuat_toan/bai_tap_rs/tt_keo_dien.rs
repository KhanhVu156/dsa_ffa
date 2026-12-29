use std::io;

fn root(parent: &mut [usize], mut x: usize) -> usize {
    while parent[x] != x {
        parent[x] = parent[parent[x]];
        x = parent[x];
    }
    x
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut edges: Vec<(usize, usize, usize)> = v[2..].chunks_exact(3).map(|e| (e[2], e[0], e[1])).collect();
    edges.sort_unstable();
    let mut parent: Vec<usize> = (0..=v[0]).collect();
    let (mut total, mut used) = (0, 0);
    for (cost, a, b) in edges {
        let (a, b) = (root(&mut parent, a), root(&mut parent, b));
        if a != b {
            parent[a] = b;
            total += cost;
            used += 1;
        }
    }
    if used + 1 == v[0] {
        println!("{total}");
    } else {
        println!("-1");
    }
}
