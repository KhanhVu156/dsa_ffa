use std::io;

fn plain(s: &str) -> String {
    s.replace('0', "o").replace('1', "l").replace("rn", "m")
}

// One letter added, removed or changed, or two neighbours swapped.
fn close(mut a: &[u8], mut b: &[u8]) -> bool {
    while let ([x, rest_a @ ..], [y, rest_b @ ..]) = (a, b) {
        if x != y {
            break;
        }
        (a, b) = (rest_a, rest_b);
    }
    while let ([rest_a @ .., x], [rest_b @ .., y]) = (a, b) {
        if x != y {
            break;
        }
        (a, b) = (rest_a, rest_b);
    }
    match (a, b) {
        ([a, c], [b, d]) => a == d && c == b,
        _ => a.len().max(b.len()) == 1,
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let real: Vec<&str> = it.by_ref().take(n).collect();
    for s in it.skip(1) {
        if real.contains(&s) {
            println!("OK");
        } else if let Some(t) =
            real.iter().find(|t| plain(t) == plain(s) || close(s.as_bytes(), t.as_bytes()))
        {
            println!("WARN {t}");
        } else {
            println!("UNKNOWN");
        }
    }
}
