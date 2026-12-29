use std::cmp::Ordering;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (x, a) = (v[1], &v[2..]);
    // Numbers from the front part come first, then the rotated part; both are sorted.
    let key = |y: i64| (y < a[0], y);
    let (mut low, mut high) = (0, a.len());
    while low < high {
        let middle = low + (high - low) / 2;
        match key(a[middle]).cmp(&key(x)) {
            Ordering::Equal => return println!("{middle}"),
            Ordering::Less => low = middle + 1,
            Ordering::Greater => high = middle,
        }
    }
    println!("-1");
}
