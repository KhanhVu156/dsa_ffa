use std::collections::VecDeque;

fn luong_cuc_dai(mut cap: Vec<Vec<u32>>, s: usize, t: usize) -> (u32, u32) {
    let n = cap.len();
    let (mut luong, mut so_lan) = (0, 0);
    loop {
        let mut cha = vec![usize::MAX; n];
        cha[s] = s;
        let mut q = VecDeque::from([s]);
        while let Some(u) = q.pop_front() {
            for v in 0..n {
                if cha[v] == usize::MAX && cap[u][v] > 0 {
                    cha[v] = u;
                    q.push_back(v);
                }
            }
        }
        if cha[t] == usize::MAX {
            return (luong, so_lan);
        }
        let mut duong = vec![];
        let mut v = t;
        while v != s {
            duong.push((cha[v], v));
            v = cha[v];
        }
        let f = duong.iter().map(|&(u, v)| cap[u][v]).min().unwrap();
        for (u, v) in duong {
            cap[u][v] -= f;
            cap[v][u] += f;
        }
        luong += f;
        so_lan += 1;
    }
}

fn main() {
    let cung = [
        (0, 1, 16), (0, 2, 13), (1, 2, 10), (2, 1, 4), (1, 3, 12),
        (3, 2, 9), (2, 4, 14), (4, 3, 7), (3, 5, 20), (4, 5, 4),
    ];
    let mut cap = vec![vec![0; 6]; 6];
    for (u, v, c) in cung {
        cap[u][v] += c;
    }
    let (luong, so_lan) = luong_cuc_dai(cap, 0, 5);
    println!("{} {}", luong, so_lan);
}
