use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let secrets: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let (mut codes, mut doubtful) = (Vec::new(), Vec::new());
    let is_name = |c: char| c.is_ascii_alphanumeric() || c == '_';
    for line in lines {
        let mut out = String::new();
        let mut rest = line;
        while let Some(c) = rest.chars().next() {
            if !is_name(c) {
                out.push(c);
                rest = &rest[1..];
                continue;
            }
            let (name, tail) = rest.split_at(rest.find(|c| !is_name(c)).unwrap_or(rest.len()));
            rest = tail;
            if secrets.contains(&name) {
                let at = codes.iter().position(|x| *x == name).unwrap_or_else(|| {
                    codes.push(name);
                    codes.len() - 1
                });
                out += &format!("N{}", at + 1);
                continue;
            }
            let lower = name.to_ascii_lowercase();
            if secrets.iter().any(|s| lower.contains(&s.to_ascii_lowercase())) && !doubtful.contains(&name) {
                doubtful.push(name);
            }
            out += name;
        }
        println!("{out}");
    }
    println!(
        "{}",
        if doubtful.is_empty() { "SAFE".to_string() } else { format!("CHECK {}", doubtful.join(" ")) }
    );
}
