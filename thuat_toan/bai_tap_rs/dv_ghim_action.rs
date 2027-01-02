use std::io;

fn hexa(s: &str, n: usize) -> bool {
    s.len() == n && s.bytes().all(|c| matches!(c, b'0'..=b'9' | b'a'..=b'f'))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut ok = true;
    for (i, line) in input.lines().enumerate().skip(1).filter(|(_, l)| !l.is_empty()) {
        let (name, reference) = line.split_once('@').unwrap_or((line, ""));
        let pinned = if line.starts_with("docker://") {
            reference.strip_prefix("sha256:").is_some_and(|d| hexa(d, 64))
        } else {
            line.starts_with("./") || hexa(reference, 40)
        };
        if !pinned {
            ok = false;
            println!("{i} {name}");
        }
    }
    if ok {
        println!("ALL PINNED");
    }
}
