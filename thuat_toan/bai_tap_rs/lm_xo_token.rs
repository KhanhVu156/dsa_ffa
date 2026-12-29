use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (capacity, rate) = (v[0], v[1]);
    let (mut level, mut last) = (capacity * 1000, 0);
    for q in v[3..].chunks(2) {
        let need = q[1] * 1000;
        level = (level + (q[0] - last) * rate).min(capacity * 1000);
        last = q[0];
        if q[1] > capacity {
            println!("NEVER");
        } else if need <= level {
            level -= need;
            println!("OK");
        } else {
            println!("WAIT {}", (need - level).div_ceil(rate));
        }
    }
}
