use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for word in input.split_whitespace() {
        let mode = u32::from_str_radix(word, 8).unwrap();
        let mut text = String::new();
        for (shift, special, letter) in [(6, 0o4000, 's'), (3, 0o2000, 's'), (0, 0o1000, 't')] {
            let bits = mode >> shift;
            text.push(if bits & 4 != 0 { 'r' } else { '-' });
            text.push(if bits & 2 != 0 { 'w' } else { '-' });
            text.push(match (mode & special != 0, bits & 1 != 0) {
                (true, true) => letter,
                (true, false) => letter.to_ascii_uppercase(),
                (false, true) => 'x',
                (false, false) => '-',
            });
        }
        if mode & 0o4000 != 0 {
            text += " SUID";
        }
        if mode & 0o1002 == 0o0002 {
            text += " WORLD";
        }
        println!("{text}");
    }
}
