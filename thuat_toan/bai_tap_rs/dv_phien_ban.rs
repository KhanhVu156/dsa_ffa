use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let v: Vec<u32> = lines.next().unwrap().trim().split('.').map(|x| x.parse().unwrap()).collect();
    let level = lines
        .skip(1)
        .filter_map(|l| l.split_once(": "))
        .map(|(head, _)| {
            let kind = head.trim_end_matches('!').split('(').next().unwrap();
            match kind {
                _ if head.ends_with('!') || kind == "BREAKING CHANGE" => 3,
                "feat" => 2,
                "fix" | "perf" => 1,
                _ => 0,
            }
        })
        .max()
        .unwrap_or(0);
    match level {
        3 => println!("{}.0.0", v[0] + 1),
        2 => println!("{}.{}.0", v[0], v[1] + 1),
        1 => println!("{}.{}.{}", v[0], v[1], v[2] + 1),
        _ => println!("NO RELEASE"),
    }
}
