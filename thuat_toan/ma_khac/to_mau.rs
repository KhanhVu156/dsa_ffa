fn to(v: usize, ke: &[Vec<usize>], so_mau: u8, mau: &mut [u8], so_nut: &mut u32) -> bool {
    *so_nut += 1;
    if v == ke.len() {
        return true;
    }
    for m in 1..=so_mau {
        if ke[v].iter().all(|&u| mau[u] != m) {
            mau[v] = m;
            if to(v + 1, ke, so_mau, mau, so_nut) {
                return true;
            }
            mau[v] = 0;
        }
    }
    false
}

fn main() {
    let canh = [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 5), (1, 6), (2, 7),
        (3, 8), (4, 9), (5, 7), (7, 9), (9, 6), (6, 8), (8, 5),
    ];
    let mut ke = vec![vec![]; 10];
    for (u, v) in canh {
        ke[u].push(v);
        ke[v].push(u);
    }
    let mut mau = [0; 10];
    let mut so_nut = 0;
    to(0, &ke, 3, &mut mau, &mut so_nut);
    println!("{}\n{:?}", so_nut, mau);
}
