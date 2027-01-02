use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut total = 0;
    for line in input.lines().skip(1).filter(|l| !l.is_empty()) {
        let (name, rest) = line.split_once(' ').unwrap();
        let samples: Vec<u64> = rest.split_whitespace().map(|x| x.parse().unwrap()).collect();
        let grown: u64 = samples.windows(2).map(|w| w[1].checked_sub(w[0]).unwrap_or(w[1])).sum();
        let restarts = samples.windows(2).filter(|w| w[1] < w[0]).count();
        total += grown;
        println!("{name} {grown} {restarts}");
    }
    println!("TOTAL {total}");
}
