use std::io;

fn show(objects: Vec<usize>) {
    if objects.is_empty() {
        return println!("0");
    }
    let text: Vec<String> = objects.iter().map(|x| x.to_string()).collect();
    println!("{}", text.join(" "));
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, roots) = (v[0], &v[3..3 + v[2]]);
    let mut next = vec![Vec::new(); n + 1];
    let mut count = vec![0; n + 1];
    for e in v[3 + v[2]..].chunks_exact(2) {
        next[e[0]].push(e[1]);
        count[e[1]] += 1;
    }
    let mut alive = vec![false; n + 1];
    let mut todo = roots.to_vec();
    while let Some(u) = todo.pop() {
        if !alive[u] {
            alive[u] = true;
            todo.extend(&next[u]);
        }
    }
    let garbage: Vec<usize> = (1..=n).filter(|&u| !alive[u]).collect();
    let mut freed = vec![false; n + 1];
    let mut todo: Vec<usize> = garbage.iter().copied().filter(|&u| count[u] == 0).collect();
    while let Some(u) = todo.pop() {
        freed[u] = true;
        for &w in &next[u] {
            count[w] -= 1;
            if count[w] == 0 && !alive[w] {
                todo.push(w);
            }
        }
    }
    let cycles = garbage.iter().copied().filter(|&u| !freed[u]).collect();
    show(garbage);
    show(cycles);
}
