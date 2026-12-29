use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut a = v[1..].to_vec();
    a.sort_unstable();
    let mut found = false;
    for i in 0..a.len() - 2 {
        if i > 0 && a[i] == a[i - 1] {
            continue;
        }
        let (mut j, mut k) = (i + 1, a.len() - 1);
        while j < k {
            let sum = a[i] + a[j] + a[k];
            if sum > 0 {
                k -= 1;
                continue;
            }
            if sum == 0 {
                println!("{} {} {}", a[i], a[j], a[k]);
                found = true;
            }
            j += 1;
            while j < k && a[j] == a[j - 1] {
                j += 1;
            }
        }
    }
    if !found {
        println!("KHONG CO");
    }
}
