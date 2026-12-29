use std::collections::VecDeque;
use std::io;

// Shortest path from 0 to the last node with free capacity, as a list of parents.
fn find_path(free: &[Vec<u64>]) -> Option<Vec<usize>> {
    let n = free.len();
    let mut parent = vec![usize::MAX; n];
    parent[0] = 0;
    let mut queue = VecDeque::from([0]);
    while let Some(u) = queue.pop_front() {
        for v in 0..n {
            if free[u][v] > 0 && parent[v] == usize::MAX {
                parent[v] = u;
                queue.push_back(v);
            }
        }
    }
    (parent[n - 1] != usize::MAX).then_some(parent)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0];
    let mut free = vec![vec![0; n]; n];
    for e in v[2..].chunks_exact(3) {
        free[e[0] - 1][e[1] - 1] += e[2] as u64;
    }
    let mut total = 0;
    while let Some(parent) = find_path(&free) {
        let mut path = Vec::new();
        let mut at = n - 1;
        while at != 0 {
            path.push((parent[at], at));
            at = parent[at];
        }
        let extra = path.iter().map(|&(a, b)| free[a][b]).min().unwrap();
        for (a, b) in path {
            free[a][b] -= extra;
            free[b][a] += extra;
        }
        total += extra;
    }
    println!("{total}");
}
