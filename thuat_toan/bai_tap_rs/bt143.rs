use std::io;

fn ackermann(n: u64, m: u64, calls: &mut u64) -> u64 {
    *calls += 1;
    match (n, m) {
        (0, _) => m + 1,
        (_, 0) => ackermann(n - 1, 1, calls),
        _ => {
            let inner = ackermann(n, m - 1, calls);
            ackermann(n - 1, inner, calls)
        }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut calls = 0;
    println!("{}\n{calls}", ackermann(v[0], v[1], &mut calls));
}
