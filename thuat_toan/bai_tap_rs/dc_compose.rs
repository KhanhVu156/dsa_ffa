use std::collections::HashMap;
use std::io;

struct Service<'a> {
    start: u64,
    healthy: u64,
    needs: Vec<(&'a str, bool)>,
}

fn running<'a>(name: &'a str, all: &HashMap<&'a str, Service<'a>>, known: &mut HashMap<&'a str, u64>) -> u64 {
    if let Some(t) = known.get(name) {
        return *t;
    }
    let service = &all[name];
    let mut ready = 0;
    for (need, health) in &service.needs {
        ready = ready.max(running(need, all, known) + if *health { all[need].healthy } else { 0 });
    }
    known.insert(name, ready + service.start);
    ready + service.start
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut all = HashMap::new();
    for line in input.lines().skip(1) {
        let p: Vec<&str> = line.split_whitespace().collect();
        let needs =
            p[3].split(',').filter_map(|n| n.split_once(':')).map(|(n, kind)| (n, kind == "h")).collect();
        all.insert(p[0], Service { start: p[1].parse().unwrap(), healthy: p[2].parse().unwrap(), needs });
    }
    let mut known = HashMap::new();
    println!("{}", all.iter().map(|(name, s)| running(name, &all, &mut known) + s.healthy).max().unwrap());
}
