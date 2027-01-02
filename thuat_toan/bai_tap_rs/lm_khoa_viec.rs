use std::io::*;

#[derive(Default)]
struct Task<'a> {
    name: &'a str,
    owner: &'a str,
    until: u32,
    number: u32,
    done: bool,
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let mut tasks: Vec<Task> =
        lines.next().unwrap().split_whitespace().map(|name| Task { name, ..Default::default() }).collect();
    let lease: u32 = lines.next().unwrap().parse().unwrap();
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let now: u32 = w[0].parse().unwrap();
        if w[2] == "claim" {
            match tasks.iter_mut().find(|t| !t.done && t.until <= now) {
                Some(t) => {
                    (t.owner, t.until, t.number) = (w[1], now + lease, t.number + 1);
                    println!("{} {} {}", w[1], t.name, t.number);
                }
                None => println!("{} WAIT", w[1]),
            }
        } else {
            let t = tasks.iter_mut().find(|t| t.name == w[3]).unwrap();
            let good = !t.done && t.owner == w[1] && t.number.to_string() == w[4];
            t.done |= good;
            println!("{}", if good { "MERGED" } else { "REFUSED" });
        }
    }
}
