use std::io;

fn permute(start: &str, rest: &str) {
    if rest.is_empty() {
        println!("{start}");
    }
    for (i, c) in rest.char_indices() {
        permute(&format!("{start}{c}"), &(rest[..i].to_string() + &rest[i + 1..]));
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    permute("", &"ABCDEF"[..input.trim().parse().unwrap()]);
}
