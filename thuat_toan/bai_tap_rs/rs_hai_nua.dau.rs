use std::io;

fn swap_larger(a: &mut [i64], b: &mut [i64]) {
    for (x, y) in a.iter_mut().zip(b) {
        if *x > *y {
            std::mem::swap(x, y);
        }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());
    let (_, k) = (it.next(), it.next().unwrap() as usize);
    let mut v: Vec<i64> = it.collect();
    let left = &mut v[..k];
    let right = &mut v[k..];
    swap_larger(left, right);
    let out: Vec<String> = v.iter().map(|x| x.to_string()).collect();
    println!("{}", out.join(" "));
}
