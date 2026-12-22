fn to_hop_ke_tiep(x: &mut [usize], n: usize) -> bool {
    let k = x.len();
    for i in (0..k).rev() {
        if x[i] < n - k + i + 1 {
            x[i] += 1;
            for j in i + 1..k {
                x[j] = x[j - 1] + 1;
            }
            return true;
        }
    }
    false
}

fn main() {
    let (n, k) = (5, 3);
    let mut x: Vec<usize> = (1..=k).collect();
    loop {
        println!("{:?}", x);
        if !to_hop_ke_tiep(&mut x, n) {
            break;
        }
    }
}
