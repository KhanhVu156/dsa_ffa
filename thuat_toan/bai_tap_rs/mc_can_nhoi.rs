use std::io;

// The bits without stuffing and the number of stuffed bits, None on an error.
fn unstuff(bits: &str) -> Option<(String, u32)> {
    let (mut out, mut last, mut run, mut removed) = (String::new(), ' ', 0, 0);
    for b in bits.chars() {
        if run == 5 {
            if b == last {
                return None;
            }
            removed += 1;
            run = 1;
        } else {
            out.push(b);
            run = if b == last { run + 1 } else { 1 };
        }
        last = b;
    }
    Some((out, removed))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    match unstuff(input.trim()) {
        Some((bits, removed)) => println!("{bits} {removed}"),
        None => println!("ERROR"),
    }
}
