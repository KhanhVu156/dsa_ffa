use std::io;

// Base64 in the URL-safe alphabet, without padding.
fn decode(text: &str) -> String {
    let (mut bits, mut n, mut out) = (0u32, 0, Vec::new());
    for c in text.bytes() {
        let x = match c {
            b'A'..=b'Z' => c - b'A',
            b'a'..=b'z' => c - b'a' + 26,
            b'0'..=b'9' => c - b'0' + 52,
            b'-' => 62,
            _ => 63,
        };
        bits = bits << 6 | u32::from(x);
        n += 6;
        if n >= 8 {
            n -= 8;
            out.push((bits >> n) as u8);
        }
    }
    String::from_utf8(out).unwrap()
}

// Enough for flat JSON with simple values; use the serde_json crate in real code.
fn field<'a>(json: &'a str, name: &str) -> &'a str {
    let (_, rest) = json.split_once(&format!("\"{name}\"")).unwrap();
    let rest = rest.trim_start_matches([' ', ':']);
    match rest.strip_prefix('"') {
        Some(text) => text.split('"').next().unwrap(),
        None => rest.split([',', '}']).next().unwrap().trim(),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let p: Vec<&str> = input.split_whitespace().collect();
    let (now, algorithm) = (p[0].parse::<u64>().unwrap(), p[1]);
    let parts: Vec<&str> = p[2].split('.').collect();
    let (header, body) = (decode(parts[0]), decode(parts[1]));
    if field(&header, "alg") != algorithm {
        println!("BAD ALG");
    } else if now >= field(&body, "exp").parse().unwrap() {
        println!("EXPIRED");
    } else {
        println!("OK {}", field(&body, "sub"));
    }
}
