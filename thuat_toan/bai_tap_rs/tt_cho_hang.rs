use std::io;

fn days(a: &[u64], limit: u64) -> u64 {
    let (mut days, mut load) = (1, 0);
    for x in a {
        if load + x > limit {
            days += 1;
            load = 0;
        }
        load += x;
    }
    days
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = &v[2..];
    let (mut low, mut high) = (*a.iter().max().unwrap(), a.iter().sum());
    while low < high {
        let middle = (low + high) / 2;
        if days(a, middle) <= v[1] {
            high = middle;
        } else {
            low = middle + 1;
        }
    }
    println!("{low}");
}
