use std::collections::VecDeque;

fn duong_it_canh_nhat(ke: &[Vec<usize>], s: usize, t: usize) -> Option<Vec<usize>> {
    let mut cha = vec![None; ke.len()];
    cha[s] = Some(s);
    let mut q = VecDeque::from([s]);
    while let Some(u) = q.pop_front() {
        for &v in &ke[u] {
            if cha[v].is_none() {
                cha[v] = Some(u);
                q.push_back(v);
            }
        }
    }
    let mut duong = vec![t];
    let mut x = t;
    while x != s {
        x = cha[x]?;
        duong.push(x);
    }
    duong.reverse();
    Some(duong)
}

fn main() {
    let n = 9;
    let canh = [(0, 1), (1, 2), (2, 0), (3, 4), (5, 6), (6, 7), (7, 8)];
    let mut ke = vec![vec![]; n];
    for (u, v) in canh {
        ke[u].push(v);
        ke[v].push(u);
    }

    let (mut so_thanh_phan, mut hai_phia) = (0, true);
    let mut mau: Vec<Option<bool>> = vec![None; n];
    for s in 0..n {
        if mau[s].is_some() {
            continue;
        }
        so_thanh_phan += 1;
        mau[s] = Some(false);
        let mut st = vec![s];
        while let Some(u) = st.pop() {
            for &v in &ke[u] {
                if mau[v].is_none() {
                    mau[v] = mau[u].map(|m| !m);
                    st.push(v);
                } else if mau[v] == mau[u] {
                    hai_phia = false;
                }
            }
        }
    }
    let co_chu_trinh = canh.len() > n - so_thanh_phan;
    println!("{} {} {}", so_thanh_phan, co_chu_trinh as u8, hai_phia as u8);
    println!("{:?}", duong_it_canh_nhat(&ke, 5, 8).unwrap());
}
