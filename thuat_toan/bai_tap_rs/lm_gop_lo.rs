use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (b, need) = (v[1] as usize, &v[2..]);
    let fixed: u32 = need.chunks(b).map(|c| c.iter().max().unwrap()).sum();
    let mut free: BinaryHeap<Reverse<u32>> = (0..b).map(|_| Reverse(0)).collect();
    let mut done = vec![];
    for x in need {
        let Reverse(start) = free.pop().unwrap();
        free.push(Reverse(start + x));
        done.push(start + x);
    }
    println!("{fixed} {}", done.iter().max().unwrap());
    println!("{}", done.iter().map(u32::to_string).collect::<Vec<_>>().join(" "));
}
