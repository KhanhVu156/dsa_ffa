use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    for (i, row) in v[1..].chunks(v[0] as usize).enumerate() {
        let mut row = row.to_vec();
        let high = row.iter().max().unwrap();
        let j = row.iter().position(|x| x == high).unwrap();
        row.swap(i, j);
        println!("{}", join(&row));
    }
}
