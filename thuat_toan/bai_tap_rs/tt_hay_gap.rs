use std::cmp::Reverse;
use std::collections::HashMap;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut count: HashMap<i64, u32> = HashMap::new();
    for x in &v[2..] {
        *count.entry(*x).or_default() += 1;
    }
    let mut values: Vec<i64> = count.keys().copied().collect();
    values.sort_unstable_by_key(|x| (Reverse(count[x]), *x));
    println!("{}", join(&values[..v[1] as usize]));
}
