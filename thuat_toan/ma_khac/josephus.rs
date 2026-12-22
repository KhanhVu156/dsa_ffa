fn josephus(n: usize, k: usize) -> (Vec<usize>, usize) {
    let mut tiep: Vec<usize> = (0..n).map(|i| (i + 1) % n).collect();
    let (mut p, mut bi_loai) = (n - 1, vec![]);
    while tiep[p] != p {
        for _ in 1..k {
            p = tiep[p];
        }
        let x = tiep[p];
        bi_loai.push(x + 1);
        tiep[p] = tiep[x];
    }
    (bi_loai, p + 1)
}

fn main() {
    let (bi_loai, con_lai) = josephus(7, 3);
    println!("{:?}\n{}", bi_loai, con_lai);
}
