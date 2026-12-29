use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut left: u32 = input.trim().parse().unwrap();
    let mut bill = 0;
    for (width, price) in [(50, 1800), (50, 1900), (100, 2200), (u32::MAX, 2600)] {
        let used = left.min(width);
        bill += used * price;
        left -= used;
    }
    println!("{bill}");
}
