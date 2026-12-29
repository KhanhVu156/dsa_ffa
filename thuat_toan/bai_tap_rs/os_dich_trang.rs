use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut table = HashMap::new();
    for line in lines.by_ref().take(n) {
        let p: Vec<u32> = line.split_whitespace().map(|x| x.parse().unwrap()).collect();
        table.insert((p[0], p[1]), p[2]);
    }
    for x in lines.next().unwrap().split_whitespace() {
        let address = u32::from_str_radix(x, 16).unwrap();
        match table.get(&(address >> 22, address >> 12 & 0x3FF)) {
            Some(frame) => println!("{:08X}", frame << 12 | address & 0xFFF),
            None => println!("LOI TRANG"),
        }
    }
}
