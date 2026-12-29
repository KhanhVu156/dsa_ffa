use std::io;

// Each state owns exactly the data it needs.
enum State {
    Start,
    Second,
    Length,
    Data { len: usize, data: Vec<u8> },
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut state = State::Start;
    let mut errors = 0;
    for word in input.split_whitespace() {
        let x = u8::from_str_radix(word, 16).unwrap();
        state = match state {
            State::Second if x == 0x55 => State::Length,
            State::Start | State::Second if x == 0xAA => State::Second,
            State::Start | State::Second => State::Start,
            State::Length if (1..=32).contains(&x) => State::Data { len: x.into(), data: Vec::new() },
            State::Length => {
                errors += 1;
                State::Start
            }
            State::Data { len, mut data } if data.len() < len => {
                data.push(x);
                State::Data { len, data }
            }
            State::Data { len, data } => {
                if data.iter().fold(len as u8, |s, y| s.wrapping_add(*y)) == x {
                    let hex: Vec<String> = data.iter().map(|y| format!("{y:02X}")).collect();
                    println!("{}", hex.join(" "));
                } else {
                    errors += 1;
                }
                State::Start
            }
        };
    }
    println!("ERR {errors}");
}
