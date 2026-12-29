use std::io;

fn hex_pair(b: &[u8]) -> Option<u8> {
    let [b'%', a, c, ..] = b else { return None };
    let digit = |x: &u8| char::from(*x).to_digit(16);
    Some((digit(a)? * 16 + digit(c)?) as u8)
}

// Decodes %XX exactly once.
fn decode(text: &str) -> Vec<u8> {
    let (mut b, mut out) = (text.as_bytes(), Vec::new());
    while let [first, rest @ ..] = b {
        match hex_pair(b) {
            Some(x) => {
                out.push(x);
                b = &b[3..];
            }
            None => {
                out.push(*first);
                b = rest;
            }
        }
    }
    out
}

fn clean(text: &str) -> Option<String> {
    let b = decode(text);
    if b.contains(&0) || b.windows(3).any(|w| hex_pair(w).is_some()) {
        return None;
    }
    let mut path = Vec::new();
    for part in b.split(|&x| x == b'/') {
        match part {
            b"" | b"." => {}
            b".." => {
                path.pop()?; // above the root
            }
            _ => path.push(String::from_utf8_lossy(part)),
        }
    }
    Some(format!("/{}", path.join("/")))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    println!("{}", clean(input.trim()).as_deref().unwrap_or("DENY"));
}
