use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());
    let (n, k) = (it.next().unwrap(), it.next().unwrap());
    let mut v: Vec<i64> = it.take(n as usize).collect();
    for _ in 0..k {
        let last = v.last().unwrap();
        v.push(v[0]);
        *v.last_mut().unwrap() += last;
    }
    let out: Vec<String> = v.iter().map(|x| x.to_string()).collect();
    println!("{}", out.join(" "));
}
