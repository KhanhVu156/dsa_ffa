use std::cmp::Reverse;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let need: [(char, &[&str]); 6] = [
        ('S', &["authn", "signature"]),
        ('T', &["tls", "signature"]),
        ('R', &["log"]),
        ('I', &["tls"]),
        ('D', &["rate"]),
        ('E', &["authz"]),
    ];
    let mut rows = vec![];
    for line in text.lines().skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let have: Vec<&str> = w[3].split(',').collect();
        let gaps: String =
            need.iter().filter(|(_, n)| !n.iter().any(|c| have.contains(c))).map(|(l, _)| *l).collect();
        let weight = match w[2] {
            "internet" => 3,
            "partner" => 2,
            _ => 1,
        };
        if !gaps.is_empty() {
            rows.push((weight * gaps.len(), format!("{}->{} {gaps}", w[0], w[1])));
        }
    }
    rows.sort_by_key(|r| Reverse(r.0));
    for (_, line) in &rows {
        println!("{line}");
    }
    println!("RISK {}", rows.iter().map(|r| r.0).sum::<usize>());
}
