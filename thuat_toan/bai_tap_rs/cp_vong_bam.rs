use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, broken) = (v[0] as usize, v[2] as usize - 1);
    let (places, keys) = v[3..].split_at(n);
    let mut ring: Vec<(u64, usize)> = places.iter().enumerate().map(|(i, &p)| (p, i)).collect();
    ring.sort_unstable();
    let owner = |x: u64| ring[ring.partition_point(|&(p, _)| p < x) % n].1;
    let mut count = vec![0; n];
    for &key in keys {
        count[owner(key)] += 1;
    }
    let text: Vec<String> = count.iter().map(|c| c.to_string()).collect();
    println!("{}", text.join(" "));
    println!("{} {}", count[broken], owner(places[broken] + 1) + 1);
}
