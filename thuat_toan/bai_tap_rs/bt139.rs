use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for run in input.trim().as_bytes().chunk_by(|a, b| a == b) {
        if run.len() > 1 {
            print!("{}", run.len());
        }
        print!("{}", char::from(run[0]));
    }
    println!();
}
