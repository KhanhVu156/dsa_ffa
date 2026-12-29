use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let tools: HashMap<&str, &str> =
        lines.by_ref().take(head[0]).map(|l| l.trim().split_once(' ').unwrap()).collect();
    let mut sessions: HashMap<&str, (bool, bool)> = HashMap::new();
    let mut blocked = 0;
    for line in lines.take(head[1]) {
        let (session, name) = line.trim().split_once(' ').unwrap();
        let Some(labels) = tools.get(name) else {
            println!("UNKNOWN");
            continue;
        };
        let state = sessions.entry(session).or_default();
        let now = (state.0 || labels.contains('P'), state.1 || labels.contains('U'));
        if labels.contains('X') && now == (true, true) {
            blocked += 1;
            println!("BLOCK");
        } else {
            *state = now;
            println!("ALLOW");
        }
    }
    println!("{blocked}");
}
