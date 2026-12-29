use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn is_armstrong(n: u32) -> bool {
    let k = n.ilog10() + 1;
    (0..k).map(|i| (n / 10u32.pow(i) % 10).pow(k)).sum::<u32>() == n
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let found: Vec<u32> = (v[0]..=v[1]).filter(|&n| is_armstrong(n)).collect();
    println!("{}", if found.is_empty() { "KHONG CO".into() } else { join(&found) });
}
