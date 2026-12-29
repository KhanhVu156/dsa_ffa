use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let s = lines.next().unwrap();
    let mut found = false;
    for (k, line) in lines.enumerate() {
        // match_indices skips overlapping matches, so test every position.
        let places: Vec<usize> = (0..line.len()).filter(|&i| line[i..].starts_with(s)).collect();
        if !places.is_empty() {
            println!("{k}: {}", join(&places));
            found = true;
        }
    }
    if !found {
        println!("KHONG CO");
    }
}
