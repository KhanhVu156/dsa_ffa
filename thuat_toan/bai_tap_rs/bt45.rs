use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    let m = 2 * n - 1;
    for i in 1..=m {
        let k = i.min(m + 1 - i);
        let row: Vec<String> =
            (1..=m).map(|j| if j <= k || j > m - k { j.to_string() } else { " ".into() }).collect();
        println!("{}", row.join(" "));
    }
}
