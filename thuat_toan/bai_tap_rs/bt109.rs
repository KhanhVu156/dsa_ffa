use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    let mut a = vec![vec![0; n]; n];
    let mut number = 0;
    for sum in 0..2 * n - 1 {
        for k in 0..=sum {
            let (i, j) = if sum % 2 == 0 { (sum - k, k) } else { (k, sum - k) };
            if i < n && j < n {
                number += 1;
                a[i][j] = number;
            }
        }
    }
    for row in a {
        println!("{}", join(&row));
    }
}
