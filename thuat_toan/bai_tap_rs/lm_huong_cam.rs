use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let rows: Vec<Vec<&str>> = text.lines().skip(1).map(|l| l.split_whitespace().collect()).collect();
    for (when, side) in [("before", "guide"), ("after", "sensor")] {
        for (how, kind) in [("tool", "computational"), ("model", "inferential")] {
            let names: Vec<&str> =
                rows.iter().filter(|r| r.len() == 3 && r[1] == when && r[2] == how).map(|r| r[0]).collect();
            println!("{kind} {side}: {}", if names.is_empty() { "none".into() } else { names.join(" ") });
        }
    }
}
