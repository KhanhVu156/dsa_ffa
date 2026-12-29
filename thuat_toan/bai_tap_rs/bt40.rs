use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: i64 = input.trim().parse().unwrap();
    let mut found = false;
    // 5s + 3l + o/3 = n and s + l + o = n give 14s + 8l = 2n.
    for standing in 1..=n / 5 {
        let rest = n - 7 * standing;
        let (lying, old) = (rest / 4, n - standing - rest / 4);
        if rest % 4 == 0 && lying > 0 && old > 0 && old % 3 == 0 {
            println!("{standing} {lying} {old}");
            found = true;
        }
    }
    if !found {
        println!("KHONG CO");
    }
}
