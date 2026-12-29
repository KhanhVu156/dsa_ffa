use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let limit: usize = lines.next().unwrap().split_whitespace().nth(1).unwrap().parse().unwrap();
    let parts: Vec<(&str, &str)> = lines.map(|l| l.split_once('|').unwrap()).collect();
    let words: usize = parts.iter().filter(|p| p.0 == "data").map(|p| p.1.split_whitespace().count()).sum();
    let order = if words > limit {
        ["data", "role", "rule", "example", "ask"]
    } else {
        ["role", "rule", "example", "data", "ask"]
    };
    for kind in order {
        for (_, text) in parts.iter().filter(|p| p.0 == kind) {
            match kind {
                "data" => println!("<data>{}</data>", text.replace("</data>", "<\\/data>")),
                "example" => println!("<example>{text}</example>"),
                _ => println!("{text}"),
            }
        }
    }
}
