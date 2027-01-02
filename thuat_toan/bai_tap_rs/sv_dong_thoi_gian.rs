use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let ahead: HashMap<&str, i64> = lines
        .by_ref()
        .take(n)
        .map(|l| l.split_once(' ').unwrap())
        .map(|(m, s)| (m, s.parse().unwrap()))
        .collect();
    let mut before = vec![];
    for (i, line) in lines.skip(1).enumerate() {
        let w: Vec<&str> = line.split_whitespace().collect();
        let logged = w[1].split(':').fold(0, |t, x| t * 60 + x.parse::<i64>().unwrap());
        before.push((i, logged, logged - ahead[w[0]], w[0], w[2]));
    }
    let mut after = before.clone();
    before.sort_by_key(|r| r.1);
    after.sort_by_key(|r| r.2);
    for (_, _, t, machine, event) in &after {
        println!("{:02}:{:02}:{:02} {machine} {event}", t / 3600, t / 60 % 60, t % 60);
    }
    println!("MOVED {}", before.iter().zip(&after).filter(|(a, b)| a.0 != b.0).count());
}
