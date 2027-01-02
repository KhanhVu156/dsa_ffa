use std::collections::{HashMap, HashSet};
use std::io;

fn play<'a>(
    machine: &mut HashMap<&'a str, &'a str>,
    tasks: &[Vec<&'a str>],
) -> (Vec<bool>, HashSet<&'a str>) {
    let mut called = HashSet::new();
    let mut changed = Vec::new();
    for task in tasks {
        let want = (task[1] != "absent").then_some(task[1]);
        let now = machine.get(task[0]).copied();
        changed.push(now != want);
        if now == want {
            continue;
        }
        called.insert(task[2]);
        match want {
            Some(v) => machine.insert(task[0], v),
            None => machine.remove(task[0]),
        };
    }
    (changed, called)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let m: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut machine: HashMap<&str, &str> = lines.by_ref().take(m).filter_map(|l| l.split_once(' ')).collect();
    let declared: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let tasks: Vec<Vec<&str>> =
        lines.skip(1).filter(|l| !l.is_empty()).map(|l| l.split_whitespace().collect()).collect();
    let (changed, called) = play(&mut machine, &tasks);
    for c in changed {
        println!("{}", if c { "changed" } else { "ok" });
    }
    let run: Vec<&str> = declared.into_iter().filter(|h| called.contains(h)).collect();
    println!("HANDLERS {}", if run.is_empty() { "none".into() } else { run.join(" ") });
    println!("SECOND RUN {}", play(&mut machine, &tasks).0.iter().filter(|&&c| c).count());
}
