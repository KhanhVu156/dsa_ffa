fn so_catalan(n: usize) -> Vec<u64> {
    let mut c = vec![1];
    for m in 0..n {
        c.push((0..=m).map(|i| c[i] * c[m - i]).sum());
    }
    c
}

fn main() {
    println!("{:?}", so_catalan(10));
}
