use std::io;

const PARTS: [(u32, &str); 13] = [
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
];

fn to_roman(mut n: u32) -> String {
    let mut out = String::new();
    for (value, text) in PARTS {
        out += &text.repeat((n / value) as usize);
        n %= value;
    }
    out
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut rest = input.trim();
    let mut n = 0;
    for (value, text) in PARTS {
        while let Some(tail) = rest.strip_prefix(text) {
            n += value;
            rest = tail;
        }
    }
    // Only the standard spelling is valid, so write the number back and compare.
    if (1..4000).contains(&n) && to_roman(n) == input.trim() {
        println!("{n}");
    } else {
        println!("KHONG HOP LE");
    }
}
