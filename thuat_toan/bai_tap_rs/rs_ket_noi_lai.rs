use std::io;
use std::time::Duration;

const FIRST: Duration = Duration::from_millis(500);
const MAX: Duration = Duration::from_secs(8);

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let attempts = input.trim().as_bytes();
    let mut delay = FIRST;
    let mut waited = Duration::ZERO;
    for (i, a) in attempts.iter().enumerate() {
        if *a == b'o' {
            println!("ONLINE {}", waited.as_millis());
            return;
        }
        if i + 1 < attempts.len() {
            waited += delay;
            delay = (delay * 2).min(MAX);
        }
    }
    println!("GIVE UP {}", waited.as_millis());
}
