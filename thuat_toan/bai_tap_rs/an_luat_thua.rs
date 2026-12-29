use std::io;
use std::net::Ipv4Addr;

struct Rule<'a> {
    protocol: &'a str,
    net: u32,
    len: u32,
    ports: (u16, u16),
}

impl Rule<'_> {
    fn covers(&self, other: &Rule) -> bool {
        let mask = u32::MAX.checked_shl(32 - self.len).unwrap_or(0);
        (self.protocol == "any" || self.protocol == other.protocol)
            && self.len <= other.len
            && self.net & mask == other.net & mask
            && self.ports.0 <= other.ports.0
            && other.ports.1 <= self.ports.1
    }
}

fn parse(line: &str) -> Rule<'_> {
    let p: Vec<&str> = line.split_whitespace().collect();
    let (ip, len) = p[2].split_once('/').unwrap();
    Rule {
        protocol: p[1],
        net: ip.parse::<Ipv4Addr>().unwrap().to_bits(),
        len: len.parse().unwrap(),
        ports: (p[3].parse().unwrap(), p[4].parse().unwrap()),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let rules: Vec<Rule> = input.lines().skip(1).map(parse).collect();
    let mut found = false;
    for (i, rule) in rules.iter().enumerate() {
        if let Some(j) = rules[..i].iter().position(|earlier| earlier.covers(rule)) {
            println!("{} {}", i + 1, j + 1);
            found = true;
        }
    }
    if !found {
        println!("NONE");
    }
}
