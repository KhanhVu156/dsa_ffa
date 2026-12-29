use std::io;

const PARTS: [&str; 4] = ["Goal", "Context", "Constraints", "Done when"];

fn has_command(text: &str) -> bool {
    text.lines().any(|line| {
        // an empty pair does not count, and its second mark may open the next pair
        let marks: Vec<usize> = line.match_indices('`').map(|m| m.0).collect();
        marks.windows(2).any(|w| w[1] > w[0] + 1)
    })
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut text = [const { String::new() }; 4];
    let mut current = 0;
    for line in input.lines() {
        let mut rest = line;
        for (i, part) in PARTS.iter().enumerate() {
            if let Some(after) = line.strip_prefix(part).and_then(|r| r.strip_prefix(':')) {
                current = i;
                rest = after;
            }
        }
        text[current] += rest;
        text[current].push('\n');
    }
    let mut ready = true;
    for (part, body) in PARTS.iter().zip(&text) {
        if body.trim().is_empty() {
            println!("MISSING {part}");
            ready = false;
        }
    }
    if !text[3].trim().is_empty() && !has_command(&text[3]) {
        println!("NO COMMAND");
        ready = false;
    }
    if ready {
        println!("READY");
    }
}
