use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let rows: Vec<&[i64]> = v[1..].chunks(v[0] as usize).collect();
    let diagonal = || rows.iter().enumerate().map(|(i, r)| r[i]);
    println!("{}", diagonal().sum::<i64>());
    let upper = rows.iter().enumerate().all(|(i, r)| r[..i].iter().all(|x| *x == 0));
    if upper {
        println!("{}", diagonal().map(i128::from).product::<i128>());
    } else {
        println!("KHONG PHAI");
    }
}
