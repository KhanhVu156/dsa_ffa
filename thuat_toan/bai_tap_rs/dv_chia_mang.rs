use std::io;
use std::net::Ipv4Addr;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut words = input.split_whitespace();
    let (net, prefix) = words.next().unwrap().split_once('/').unwrap();
    let mut start = u64::from(u32::from(net.parse::<Ipv4Addr>().unwrap()));
    let end = start + (1 << (32 - prefix.parse::<u32>().unwrap()));
    for hosts in words.map(|w| w.parse::<u64>().unwrap()) {
        let size = (hosts + 5).next_power_of_two().max(16);
        let at = start.next_multiple_of(size);
        if at + size > end {
            println!("NO ROOM");
            continue;
        }
        start = at + size;
        println!("{}/{}", Ipv4Addr::from(at as u32), 32 - size.trailing_zeros());
    }
}
