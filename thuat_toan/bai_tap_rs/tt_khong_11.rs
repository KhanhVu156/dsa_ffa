use std::io;

fn write(s: &mut String, n: usize) {
    if s.len() == n {
        return println!("{s}");
    }
    for c in ['0', '1'] {
        if c == '0' || !s.ends_with('1') {
            s.push(c);
            write(s, n);
            s.pop();
        }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    write(&mut String::new(), input.trim().parse().unwrap());
}
