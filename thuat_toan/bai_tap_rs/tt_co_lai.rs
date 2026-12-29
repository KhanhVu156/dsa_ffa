use std::io;

type Edge = (usize, usize, i64);
// Bellman-Ford; true when a round after n - 1 rounds still improves something.
fn relax(edges: &[Edge], dist: &mut [Option<i64>]) -> bool {
    let mut changed = false;
    for _ in 1..dist.len() {
        changed = false;
        for &(u, v, c) in edges {
            if let Some(d) = dist[u]
                && dist[v].is_none_or(|old| d + c < old)
            {
                dist[v] = Some(d + c);
                changed = true;
            }
        }
    }
    changed
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let edges: Vec<Edge> = v[2..].chunks_exact(3).map(|e| (e[0] as usize, e[1] as usize, e[2])).collect();
    if relax(&edges, &mut vec![Some(0); n + 1]) {
        return println!("CO CHU TRINH AM");
    }
    let mut dist = vec![None; n + 1];
    dist[1] = Some(0);
    relax(&edges, &mut dist);
    let out: Vec<String> = dist[1..].iter().map(|d| d.map_or("X".into(), |d| d.to_string())).collect();
    println!("{}", out.join(" "));
}
