use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let (a, b) = (lines.next().unwrap().trim(), lines.next().unwrap().trim());
    let only_a = a.bytes().zip(b.bytes()).filter(|(x, y)| x > y).count();
    let only_b = a.bytes().zip(b.bytes()).filter(|(x, y)| x < y).count();
    let n = only_a + only_b;
    // row n of Pascal's triangle; n <= 100 fits in u128
    let mut row = vec![1u128];
    for _ in 0..n {
        let mut next = vec![1u128];
        next.extend(row.windows(2).map(|w| w[0] + w[1]));
        next.push(1);
        row = next;
    }
    let tail: u128 = row[only_a.max(only_b)..].iter().sum();
    let verdict = if 40 * tail >= 1u128 << n {
        "UNCLEAR"
    } else if only_a > only_b {
        "A"
    } else {
        "B"
    };
    println!("{only_a} {only_b} {verdict}");
}
