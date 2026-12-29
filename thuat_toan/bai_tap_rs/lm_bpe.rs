use std::cmp::Reverse;
use std::collections::HashMap;
use std::io;

fn merge(s: &[String], a: &str, b: &str) -> Vec<String> {
    let (mut out, mut i) = (vec![], 0);
    while i < s.len() {
        if i + 1 < s.len() && s[i] == a && s[i + 1] == b {
            out.push(format!("{a}{b}"));
            i += 2;
        } else {
            out.push(s[i].clone());
            i += 1;
        }
    }
    out
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let k: usize = it.next().unwrap().parse().unwrap();
    let split = |w: &str| w.chars().map(String::from).collect::<Vec<_>>();
    let mut words = vec![];
    for _ in 0..n {
        let w = split(it.next().unwrap());
        words.push((w, it.next().unwrap().parse::<u32>().unwrap()));
    }
    let mut target = split(it.next().unwrap());
    for _ in 0..k {
        let mut pairs: HashMap<(String, String), u32> = HashMap::new();
        for (s, c) in &words {
            for p in s.windows(2) {
                *pairs.entry((p[0].clone(), p[1].clone())).or_default() += c;
            }
        }
        let Some((Reverse(count), (a, b))) = pairs.into_iter().map(|(p, c)| (Reverse(c), p)).min() else {
            break;
        };
        println!("{a} {b} {count}");
        for (s, _) in &mut words {
            *s = merge(s, &a, &b);
        }
        target = merge(&target, &a, &b);
    }
    println!("{}", target.join(" "));
}
