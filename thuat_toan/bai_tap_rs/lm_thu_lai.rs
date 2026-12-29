use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let mut number = || it.next().unwrap().parse::<u64>().unwrap();
    let (m, base, cap) = (number(), number(), number());
    let mut total = 0;
    for (i, reply) in (1..=m).zip(it) {
        let (code, after) = reply.split_once(':').unwrap_or((reply, "0"));
        match code.parse::<u32>().unwrap() {
            200 => return println!("OK {i} {total}"),
            429 | 500..=599 if i == m => return println!("GIVEUP {code} {i} {total}"),
            429 | 500..=599 => {
                let wait = cap.min(base << (i - 1)).max(after.parse().unwrap());
                total += wait;
                println!("WAIT {wait}");
            }
            _ => return println!("FAIL {code} {i} {total}"),
        }
    }
}
