use std::io;

// Depth-first search without recursion; adds nodes to done as they finish.
fn walk(start: usize, next: &[Vec<usize>], seen: &mut [bool], done: &mut Vec<usize>) {
    seen[start] = true;
    let mut stack = vec![(start, 0)];
    while let Some((u, i)) = stack.last_mut() {
        if let Some(&v) = next[*u].get(*i) {
            *i += 1;
            if !seen[v] {
                seen[v] = true;
                stack.push((v, 0));
            }
        } else {
            done.push(*u);
            stack.pop();
        }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0];
    let mut out = vec![Vec::new(); n + 1];
    let mut back = vec![Vec::new(); n + 1];
    for e in v[2..].chunks_exact(2) {
        out[e[0]].push(e[1]);
        back[e[1]].push(e[0]);
    }
    let (mut order, mut seen) = (Vec::new(), vec![false; n + 1]);
    for u in 1..=n {
        if !seen[u] {
            walk(u, &out, &mut seen, &mut order);
        }
    }
    let mut sizes = Vec::new();
    seen.fill(false);
    for &u in order.iter().rev() {
        if !seen[u] {
            let mut group = Vec::new();
            walk(u, &back, &mut seen, &mut group);
            sizes.push(group.len());
        }
    }
    println!("{} {}", sizes.len(), sizes.iter().max().unwrap());
}
