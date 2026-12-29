use std::collections::HashSet;
use std::io;

fn numbers(line: &str) -> Vec<u64> {
    line.split_whitespace().map(|x| x.parse().unwrap()).collect()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines().map(numbers);
    let head = lines.next().unwrap();
    let (m, k) = (head[0], head[1] as usize);
    let hashes: Vec<Vec<u64>> = lines.by_ref().take(k).collect();
    let added: HashSet<u64> = lines.next().unwrap().into_iter().collect();
    let bits = |x: u64| hashes.iter().map(move |h| (h[0] * x + h[1]) % m);
    let set: HashSet<u64> = added.iter().flat_map(|&x| bits(x)).collect();
    for x in lines.next().unwrap() {
        let maybe = bits(x).all(|b| set.contains(&b));
        println!(
            "{}",
            if !maybe {
                "NO"
            } else if added.contains(&x) {
                "YES"
            } else {
                "FALSE"
            }
        );
    }
}
