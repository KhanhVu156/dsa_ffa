use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut stack, mut best): (Vec<(usize, u64)>, u64) = (Vec::new(), 0); // (start, height), heights rising
    for (i, h) in v[1..].iter().copied().chain([0]).enumerate() {
        let mut start = i;
        while let Some((from, height)) = stack.pop_if(|top| top.1 >= h) {
            best = best.max(height * (i - from) as u64);
            start = from;
        }
        stack.push((start, h));
    }
    println!("{best}");
}
