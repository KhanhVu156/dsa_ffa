use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let rows: Vec<&[i64]> = v[1..].chunks(n).collect();
    let mut found = false;
    for (i, r) in rows.iter().enumerate() {
        for (j, x) in r.iter().enumerate() {
            let column = || rows.iter().map(|r| &r[j]);
            let low_high = r.iter().min() == Some(x) && column().max() == Some(x);
            let high_low = r.iter().max() == Some(x) && column().min() == Some(x);
            if low_high || high_low {
                println!("{i} {j} {x}");
                found = true;
            }
        }
    }
    if !found {
        println!("KHONG CO");
    }
}
