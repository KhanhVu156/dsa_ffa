use std::io;

const N: usize = 5000;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut prime = [true; N + 1];
    (prime[0], prime[1]) = (false, false);
    for i in 2..=N.isqrt() {
        if prime[i] {
            for j in (i * i..=N).step_by(i) {
                prime[j] = false;
            }
        }
    }
    let mut count = [0; N + 1];
    for i in 1..=N {
        count[i] = count[i - 1] + prime[i] as usize;
    }
    for q in v[1..].chunks_exact(2) {
        println!("{}", count[q[1]] - count[q[0] - 1]);
    }
}
