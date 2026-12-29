use std::io;
use std::time::Duration;

const FIRST: Duration = Duration::from_millis(500);
const MAX: Duration = Duration::from_secs(8);

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let attempts = input.trim().as_bytes();
    let mut delay = FIRST;
    let mut waited = Duration::ZERO;
    for a in attempts {
        // b'o' means the attempt worked.
    }
    println!("GIVE UP {}", waited.as_millis());
}
