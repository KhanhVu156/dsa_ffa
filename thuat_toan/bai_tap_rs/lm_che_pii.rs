use std::io;

fn luhn(s: &str) -> bool {
    let sum: u32 = s
        .bytes()
        .rev()
        .enumerate()
        .map(|(i, c)| {
            let x = u32::from(c - b'0') * (1 + i as u32 % 2);
            if x > 9 { x - 9 } else { x }
        })
        .sum();
    sum.is_multiple_of(10)
}

fn kind(w: &str) -> Option<(usize, String)> {
    if let Some((user, host)) = w.split_once('@') {
        let email = !user.is_empty()
            && !host.contains('@')
            && host.contains('.')
            && !host.starts_with('.')
            && !host.ends_with('.');
        return email.then(|| (0, w.to_string()));
    }
    let digits = w.replace('-', "");
    if digits.is_empty() || !digits.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    if (13..=19).contains(&digits.len()) && luhn(&digits) {
        return Some((1, digits));
    }
    (digits == w && w.len() == 10 && w.starts_with('0')).then_some((2, digits))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut seen: [Vec<String>; 3] = Default::default();
    let mut out = vec![];
    for w in input.split_whitespace() {
        out.push(match kind(w) {
            None => w.to_string(),
            Some((k, value)) => {
                let i = seen[k].iter().position(|x| *x == value).unwrap_or_else(|| {
                    seen[k].push(value);
                    seen[k].len() - 1
                });
                format!("<{}_{}>", ["EMAIL", "CARD", "PHONE"][k], i + 1)
            }
        });
    }
    println!("{}", out.join(" "));
}
