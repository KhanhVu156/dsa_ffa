use std::io;

fn sort(a: &mut [i64]) -> u64 {
    if a.len() < 2 {
        return 0;
    }
    let (left, right) = a.split_at_mut(a.len() / 2);
    let mut count = sort(left) + sort(right);
    let (mut merged, mut i) = (Vec::with_capacity(left.len() + right.len()), 0);
    for &x in right.iter() {
        while i < left.len() && left[i] <= x {
            merged.push(left[i]);
            i += 1;
        }
        count += (left.len() - i) as u64;
        merged.push(x);
    }
    merged.extend(&left[i..]);
    a.copy_from_slice(&merged);
    count
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut a: Vec<i64> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    println!("{}", sort(&mut a));
}
