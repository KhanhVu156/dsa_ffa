use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let (mut ok, mut never) = (vec![], vec![]);
    for line in text.lines().skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let v: Vec<u64> = w[1..].iter().map(|x| x.parse().unwrap()).collect();
        if v[2] > 0 { ok.push((v[0] * v[1] / v[2], w[0])) } else { never.push(w[0]) }
    }
    ok.sort();
    never.sort();
    for (cost, name) in ok {
        println!("{name} {cost}");
    }
    for name in never {
        println!("{name} NEVER");
    }
}
