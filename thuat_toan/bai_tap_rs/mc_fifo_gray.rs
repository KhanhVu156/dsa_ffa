use std::io;

fn binary(gray: u32) -> u32 {
    (1..32).fold(gray, |b, i| b ^ gray >> i)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let bits: u32 = lines.next().unwrap().split(' ').next().unwrap().parse().unwrap();
    for line in lines {
        let p: Vec<u32> =
            line.split_whitespace().map(|x| binary(u32::from_str_radix(x, 16).unwrap())).collect();
        let used = p[0].wrapping_sub(p[1]) & ((2 << bits) - 1);
        let note = if used == 0 {
            " EMPTY"
        } else if used == 1 << bits {
            " FULL"
        } else {
            ""
        };
        println!("{used}{note}");
    }
}
