use std::io;

fn write(s: &mut String, open: usize, close: usize, n: usize) {
    if close == n {
        return println!("{s}");
    }
    if open < n {
        s.push('(');
        write(s, open + 1, close, n);
        s.pop();
    }
    if close < open {
        s.push(')');
        write(s, open, close + 1, n);
        s.pop();
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    write(&mut String::new(), 0, 0, input.trim().parse().unwrap());
}
