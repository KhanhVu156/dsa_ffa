use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    let mut sum = vec![0; n];
    for i in 1..n {
        for j in (2 * i..n).step_by(i) {
            sum[j] += i;
        }
    }
    let perfect: Vec<usize> = (2..n).filter(|&x| sum[x] == x).collect();
    println!("{}", join(&perfect));
}
