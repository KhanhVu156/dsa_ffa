use std::io;

// Returns a slice of v, not a copy.
fn best_window(v: &[i64], k: usize) -> &[i64] {
    todo!()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());
    let (_, k) = (it.next(), it.next().unwrap() as usize);
    let v: Vec<i64> = it.collect();
    let w = best_window(&v, k);
    println!("{}", w.iter().sum::<i64>());
    let out: Vec<String> = w.iter().map(|x| x.to_string()).collect();
    println!("{}", out.join(" "));
}
