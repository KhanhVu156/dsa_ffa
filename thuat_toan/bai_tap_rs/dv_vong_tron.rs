use std::io;

struct Server<'a> {
    name: &'a str,
    weight: i32,
    score: i32,
    up: bool,
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().split_whitespace().next().unwrap().parse().unwrap();
    let mut servers: Vec<Server> = lines
        .by_ref()
        .take(n)
        .filter_map(|l| l.split_once(' '))
        .map(|(name, w)| Server { name, weight: w.trim().parse().unwrap(), score: 0, up: true })
        .collect();
    for line in lines.filter(|l| !l.is_empty()) {
        if let Some((event, name)) = line.split_once(' ') {
            servers.iter_mut().filter(|s| s.name == name).for_each(|s| s.up = event == "up");
            continue;
        }
        let (mut total, mut best): (i32, Option<usize>) = (0, None);
        for i in (0..n).filter(|&i| servers[i].up).collect::<Vec<_>>() {
            servers[i].score += servers[i].weight;
            total += servers[i].weight;
            if best.is_none_or(|b| servers[i].score > servers[b].score) {
                best = Some(i);
            }
        }
        match best {
            Some(b) => {
                servers[b].score -= total;
                println!("{}", servers[b].name);
            }
            None => println!("503"),
        }
    }
}
