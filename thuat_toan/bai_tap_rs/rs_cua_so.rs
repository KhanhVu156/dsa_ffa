use std::io;

fn best_window(v: &[i64], k: usize) -> &[i64] {
    let mut sum: i64 = v[..k].iter().sum();
    let (mut best, mut start) = (sum, 0);
    for i in k..v.len() {
        sum += v[i] - v[i - k];
        if sum > best {
            best = sum;
            start = i - k + 1;
        }
    }
    &v[start..start + k]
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
