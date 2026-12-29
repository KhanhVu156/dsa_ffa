use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let weights = &v[2..];
    let mut ran = vec![0; weights.len()];
    for _ in 0..v[1] {
        // Compare ran / weight without division.
        let next = (0..ran.len()).min_by(|&i, &j| (ran[i] * weights[j]).cmp(&(ran[j] * weights[i]))).unwrap();
        ran[next] += 1;
    }
    println!("{}", join(&ran));
}
