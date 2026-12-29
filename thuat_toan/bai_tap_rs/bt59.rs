use std::io;

const STEMS: [&str; 10] = ["Canh", "Tan", "Nham", "Quy", "Giap", "At", "Binh", "Dinh", "Mau", "Ky"];

const BRANCHES: [&str; 12] =
    ["Than", "Dau", "Tuat", "Hoi", "Ti", "Suu", "Dan", "Mao", "Thin", "Ty", "Ngo", "Mui"];
fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let y: usize = input.trim().parse().unwrap();
    println!("{} {}\n{}", STEMS[y % 10], BRANCHES[y % 12], y + 60);
}
