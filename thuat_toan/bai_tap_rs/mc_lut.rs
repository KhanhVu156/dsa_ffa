use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut stack: Vec<u16> = Vec::new();
    for token in input.split_whitespace() {
        let x = match token {
            "A" => 0xAAAA,
            "B" => 0xCCCC,
            "C" => 0xF0F0,
            "D" => 0xFF00,
            "0" => 0,
            "1" => 0xFFFF,
            "~" => !stack.pop().unwrap(),
            op => {
                let (b, a) = (stack.pop().unwrap(), stack.pop().unwrap());
                match op {
                    "&" => a & b,
                    "|" => a | b,
                    _ => a ^ b,
                }
            }
        };
        stack.push(x);
    }
    let lut = stack[0];
    // An input matters when flipping it changes some entry of the table.
    let matters = |i: usize| (0..16).any(|n| (lut >> n ^ lut >> (n ^ 1 << i)) & 1 == 1);
    let used: String = "ABCD".chars().enumerate().filter(|(i, _)| matters(*i)).map(|(_, c)| c).collect();
    println!("{lut:04X} {}", if used.is_empty() { "-" } else { &used });
}
