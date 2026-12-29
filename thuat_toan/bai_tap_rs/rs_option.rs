use std::collections::HashMap;
use std::io;

fn boss_of_boss<'a>(bosses: &HashMap<&'a str, &'a str>, name: &str) -> Option<&'a str> {
    let boss = bosses.get(name)?;
    bosses.get(boss).copied()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    it.next();
    let mut bosses = HashMap::new();
    for _ in 0..n {
        bosses.insert(it.next().unwrap(), it.next().unwrap());
    }
    for name in it {
        println!("{}", boss_of_boss(&bosses, name).unwrap_or("none"));
    }
}
