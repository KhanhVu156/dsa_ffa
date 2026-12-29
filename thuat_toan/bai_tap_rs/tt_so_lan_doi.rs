use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn pass(a: &mut [i64]) -> u64 {
    let mut swaps = 0;
    for i in 1..a.len() {
        if a[i - 1] > a[i] {
            a.swap(i - 1, i);
            swaps += 1;
        }
    }
    swaps
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut a = v[1..].to_vec();
    let mut total = pass(&mut a);
    let first = join(&a);
    loop {
        match pass(&mut a) {
            0 => break,
            n => total += n,
        }
    }
    println!("{total}\n{first}");
}
