use std::io;

fn fits(kind: &str, v: &str) -> bool {
    match kind {
        "int" => {
            let digits = v.strip_prefix('-').unwrap_or(v);
            !digits.is_empty() && digits.bytes().all(|c| c.is_ascii_digit())
        }
        "bool" => v == "true" || v == "false",
        _ => kind.strip_prefix("enum:").is_none_or(|list| list.split(',').any(|x| x == v)),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let schema: Vec<Vec<&str>> =
        lines.by_ref().take(head[0]).map(|l| l.split_whitespace().collect()).collect();
    for line in lines.take(head[1]) {
        let args: Vec<(&str, &str)> = line.split_whitespace().filter_map(|x| x.split_once('=')).collect();
        let mut errors = vec![];
        for f in &schema {
            match args.iter().find(|a| a.0 == f[0]) {
                None if f[2] == "yes" => errors.push(format!("missing {}", f[0])),
                Some(a) if !fits(f[1], a.1) => errors.push(format!("bad {}", f[0])),
                _ => {}
            }
        }
        for (name, _) in args {
            if schema.iter().all(|f| f[0] != name) {
                errors.push(format!("unknown {name}"));
            }
        }
        println!("{}", if errors.is_empty() { "OK".into() } else { errors.join(", ") });
    }
}
