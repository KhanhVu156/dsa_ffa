use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut left: Vec<u64> = (1..=v[0]).collect();
    let mut k = v[1] - 1;
    let mut out = Vec::new();
    for i in (0..v[0]).rev() {
        let block: u64 = (1..=i).product();
        out.push(left.remove((k / block) as usize));
        k %= block;
    }
    println!("{}", join(&out));
}
