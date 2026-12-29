use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut stack, mut lowest) = (Vec::new(), i64::MIN);
    for &x in &v[1..] {
        if x < lowest {
            return println!("NO");
        }
        while let Some(y) = stack.pop_if(|y| *y < x) {
            lowest = y;
        }
        stack.push(x);
    }
    println!("YES");
}
