use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut out = String::new();
    for c in input.trim_end_matches('\n').chars() {
        match c {
            '&' => out += "&amp;",
            '<' => out += "&lt;",
            '>' => out += "&gt;",
            '"' => out += "&quot;",
            '\'' => out += "&#x27;",
            _ => out.push(c),
        }
    }
    println!("{out}");
}
