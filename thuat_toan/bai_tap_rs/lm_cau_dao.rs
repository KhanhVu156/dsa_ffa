use std::io;

enum Breaker {
    Closed(u32),
    Open(u32),
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let mut number = || it.next().unwrap().parse::<u32>().unwrap();
    let (limit, pause, n) = (number(), number(), number());
    let (mut breaker, mut wasted) = (Breaker::Closed(0), 0);
    for _ in 0..n {
        let t: u32 = it.next().unwrap().parse().unwrap();
        let up = it.next().unwrap() == "up";
        breaker = match breaker {
            Breaker::Open(since) if t - since < pause => {
                println!("backup");
                Breaker::Open(since)
            }
            _ if up => {
                println!("main");
                Breaker::Closed(0)
            }
            _ => {
                println!("main>backup");
                wasted += 1;
                match breaker {
                    Breaker::Closed(bad) if bad + 1 < limit => Breaker::Closed(bad + 1),
                    _ => Breaker::Open(t),
                }
            }
        };
    }
    println!("{wasted}");
}
