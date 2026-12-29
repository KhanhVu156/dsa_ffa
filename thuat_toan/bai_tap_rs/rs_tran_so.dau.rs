use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines().skip(1) {
        let v: Vec<u8> = line.split_whitespace().map(|x| x.parse().unwrap()).collect();
        let (a, b) = (v[0], v[1]);
        // In a debug build this line panics when a + b is above 255.
        println!("{}", a + b);
    }
}
