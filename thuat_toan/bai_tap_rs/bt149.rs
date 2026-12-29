use std::io;

fn find(a: &[i64], x: i64, from: usize) -> Option<usize> {
    if a.is_empty() {
        return None;
    }
    let middle = a.len() / 2;
    if a[middle] == x {
        Some(from + middle)
    } else if a[middle] < x {
        find(&a[middle + 1..], x, from + middle + 1)
    } else {
        find(&a[..middle], x, from)
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (x, a) = v[1..].split_last().unwrap();
    match find(a, *x, 0) {
        Some(i) => println!("{i}"),
        None => println!("-1"),
    }
}
