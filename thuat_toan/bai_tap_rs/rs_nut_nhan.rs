use std::io;

#[derive(Debug)]
enum Event {
    Short,
    Double,
    Long,
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    let mut presses = v.chunks_exact(2).map(|p| (p[0], p[1])).peekable();
    while let Some((at, held)) = presses.next() {
        let event = if held >= 500 {
            Event::Long
        } else if presses.next_if(|&(t, h)| h < 500 && t - (at + held) <= 300).is_some() {
            Event::Double
        } else {
            Event::Short
        };
        println!("{}", format!("{event:?}").to_uppercase());
    }
}
