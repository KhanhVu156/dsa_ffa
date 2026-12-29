use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u64 = input.trim().parse().unwrap();
    let (mut m, mut sum) = (0, 0);
    while sum + m + 1 < n {
        m += 1;
        sum += m;
    }
    println!("{m}");
}
