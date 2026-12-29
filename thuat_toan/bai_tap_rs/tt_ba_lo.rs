use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut best = vec![0; v[1] + 1];
    for item in v[2..].chunks_exact(2) {
        let (weight, value) = (item[0], item[1]);
        for w in (weight..=v[1]).rev() {
            best[w] = best[w].max(best[w - weight] + value);
        }
    }
    println!("{}", best[v[1]]);
}
