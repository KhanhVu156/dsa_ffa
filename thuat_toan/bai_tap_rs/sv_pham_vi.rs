use std::io::*;
use std::net::Ipv4Addr;

fn number(ip: &str) -> u64 {
    u32::from(ip.parse::<Ipv4Addr>().unwrap()) as u64
}

fn inside(ip: &str, net: &str) -> bool {
    let (base, bits) = net.split_once('/').unwrap();
    let shift = 32 - bits.parse::<u32>().unwrap();
    number(ip) >> shift == number(base) >> shift
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let rules: Vec<(&str, &str)> = lines.by_ref().take(n).map(|l| l.split_once(' ').unwrap()).collect();
    for ip in lines.skip(1) {
        if let Some((_, net)) = rules.iter().find(|(kind, net)| *kind == "deny" && inside(ip, net)) {
            println!("{ip} EXCLUDED BY {net}");
        } else if rules.iter().any(|(kind, net)| *kind == "allow" && inside(ip, net)) {
            println!("{ip} IN SCOPE");
        } else {
            println!("{ip} NOT IN SCOPE");
        }
    }
}
