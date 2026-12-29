use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let mut x = u32::from_str_radix(lines.next().unwrap().split(' ').next().unwrap(), 16).unwrap();
    for line in lines {
        let v: Vec<u32> = line.split_whitespace().skip(1).map(|t| t.parse().unwrap()).collect();
        match &line[..3] {
            "SET" => x |= 1 << v[0],
            "CLR" => x &= !(1 << v[0]),
            "TOG" => x ^= 1 << v[0],
            _ => {
                let mask = (1 << v[1]) - 1;
                x = x & !(mask << v[0]) | v[2] << v[0];
            }
        }
    }
    println!("{x:08X}");
}
