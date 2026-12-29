use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: i32 = input.trim().parse().unwrap();
    let bytes: Vec<String> = n.to_be_bytes().iter().map(|b| format!("{b:08b}")).collect();
    println!("{}\n{n:08X}", bytes.join(" "));
}
