use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (block, limit) = (head[1], head[2]);
    let mut cache: Vec<Vec<&str>> = vec![]; // oldest first
    let (mut hits, mut total) = (0, 0);
    for line in lines.take(head[0]) {
        let t: Vec<&str> = line.split_whitespace().collect();
        let prefix = |i: usize| t[..(i + 1) * block].to_vec();
        let blocks = t.len() / block;
        let found = (0..blocks).take_while(|&i| cache.contains(&prefix(i))).count() * block;
        for i in 0..blocks {
            let key = prefix(i);
            cache.retain(|x| *x != key);
            cache.push(key);
            if cache.len() > limit {
                cache.remove(0);
            }
        }
        println!("{found} {}", t.len() - found);
        hits += found;
        total += t.len();
    }
    println!("{:.1}", 100.0 * hits as f64 / total as f64);
}
