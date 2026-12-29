use std::io;

fn paint(next: &[Vec<usize>], k: usize, colors: &mut Vec<usize>) -> bool {
    let v = colors.len();
    if v == next.len() {
        return true;
    }
    // One new color at most: the names of the colors do not matter.
    let used = colors.iter().max().map_or(0, |c| c + 1);
    for c in 0..k.min(used + 1) {
        if next[v].iter().all(|&u| colors.get(u) != Some(&c)) {
            colors.push(c);
            if paint(next, k, colors) {
                return true;
            }
            colors.pop();
        }
    }
    false
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut next = vec![Vec::new(); v[0]];
    for e in v[2..].chunks_exact(2) {
        next[e[0] - 1].push(e[1] - 1);
        next[e[1] - 1].push(e[0] - 1);
    }
    println!("{}", (1..).find(|&k| paint(&next, k, &mut Vec::new())).unwrap());
}
