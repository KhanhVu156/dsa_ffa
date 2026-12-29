use std::collections::BTreeSet;
use std::io;

fn level(who: &str) -> usize {
    match who {
        "all" | "guest" => 0,
        "staff" => 1,
        _ => 2,
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines().map(|l| l.split_whitespace().collect::<Vec<_>>());
    let head: Vec<usize> = lines.next().unwrap().iter().map(|x| x.parse().unwrap()).collect();
    let docs: Vec<Vec<&str>> = lines.by_ref().take(head[0]).collect();
    let (mut right, mut made_up) = (0, 0);
    for q in lines.take(head[1]) {
        let words: BTreeSet<&str> = q[2..].iter().copied().collect();
        let (mut chosen, mut best) = ("none", 0);
        for d in docs.iter().filter(|d| level(d[1]) <= level(q[0])) {
            let score = words.iter().filter(|w| d[2..].contains(w)).count();
            if score >= head[2] && score > best {
                (chosen, best) = (d[0], score);
            }
        }
        let ok = chosen == q[1];
        right += usize::from(ok);
        made_up += usize::from(!ok && q[1] == "none");
        println!("{} {chosen}", if ok { "PASS" } else { "FAIL" });
    }
    println!("{right}/{} {made_up}", head[1]);
}
