use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let mut a = v[1..=n].to_vec();
    println!("{}", a.iter().filter(|x| **x > 0).sum::<i64>());
    a.remove(v[n + 1] as usize);
    println!("{}", join(&a));
}
