use std::cmp::Reverse;
use std::io;

struct Task<'a> {
    name: &'a str,
    trigger: u32,
    priority: u32,
    left: u32,
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut tasks: Vec<Task> = input
        .lines()
        .skip(1)
        .map(|line| {
            let (name, rest) = line.split_once(' ').unwrap();
            let v: Vec<u32> = rest.split_whitespace().map(|x| x.parse().unwrap()).collect();
            Task { name, trigger: v[0], priority: v[1], left: v[2] }
        })
        .collect();
    let mut now = 0;
    while !tasks.is_empty() {
        let ready = tasks.iter_mut().filter(|t| t.trigger <= now);
        let next = ready.max_by_key(|t| (t.priority, Reverse(t.trigger)));
        now += 1;
        if let Some(t) = next {
            t.left -= 1;
            if t.left == 0 {
                println!("{} {now}", t.name);
            }
        }
        tasks.retain(|t| t.left > 0);
    }
}
