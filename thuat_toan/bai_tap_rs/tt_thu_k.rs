use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut a, mut b) = v[3..].split_at(v[0] as usize);
    let mut last = 0;
    for _ in 0..v[2] {
        let from_a = b.is_empty() || !a.is_empty() && a[0] <= b[0];
        last = *if from_a { a.split_off_first() } else { b.split_off_first() }.unwrap();
    }
    println!("{last}");
}
