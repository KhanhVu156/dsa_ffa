use std::io;
use std::net::Ipv4Addr;

fn top_bits(ip: &str, n: u32) -> u32 {
    let x = ip.parse::<Ipv4Addr>().unwrap().to_bits();
    x.checked_shr(32 - n).unwrap_or(0) // shifting by 32 is not allowed
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let routes: Vec<(&str, &str, u32)> = it
        .by_ref()
        .take(n)
        .map(|r| {
            let (ip, len) = r.split_once('/').unwrap();
            (r, ip, len.parse().unwrap())
        })
        .collect();
    for x in it.skip(1) {
        let fits = routes.iter().filter(|(_, ip, len)| top_bits(x, *len) == top_bits(ip, *len));
        println!("{}", fits.max_by_key(|(_, _, len)| len).map_or("-", |r| r.0));
    }
}
