fn main() {
    let so_hang = 8;
    let mut c: Vec<Vec<u64>> = vec![];
    for n in 0..so_hang {
        let mut hang = vec![1; n + 1];
        for k in 1..n {
            hang[k] = c[n - 1][k - 1] + c[n - 1][k];
        }
        println!("{:?}", hang);
        c.push(hang);
    }
}
