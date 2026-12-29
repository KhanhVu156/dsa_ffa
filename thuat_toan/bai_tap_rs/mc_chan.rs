use std::io;

struct Section<'a> {
    task: usize,
    mutex: &'a str,
    length: u32,
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().split(' ').next().unwrap().parse().unwrap();
    let sections: Vec<Section> = lines
        .map(|line| {
            let p: Vec<&str> = line.split_whitespace().collect();
            Section { task: p[0].parse().unwrap(), mutex: p[1], length: p[2].parse().unwrap() }
        })
        .collect();
    // Priority ceiling: the most important task that uses the mutex.
    let ceiling = |m: &str| sections.iter().filter(|s| s.mutex == m).map(|s| s.task).min().unwrap();
    for i in 1..=n {
        let blocking = sections.iter().filter(|s| s.task > i && ceiling(s.mutex) <= i);
        print!("{} ", blocking.map(|s| s.length).max().unwrap_or(0));
    }
    println!();
}
