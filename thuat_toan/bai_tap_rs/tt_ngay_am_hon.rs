use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = &v[1..];
    let (mut wait, mut stack) = (vec![0; a.len()], Vec::new());
    for (i, x) in a.iter().enumerate() {
        while let Some(j) = stack.pop_if(|j: &mut usize| a[*j] < *x) {
            wait[j] = i - j;
        }
        stack.push(i);
    }
    println!("{}", join(&wait));
}
