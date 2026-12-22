fn may_ban_ve(gia: u32, tra: u32, menh_gia: &[u32]) -> Option<Vec<u32>> {
    let mut con = tra.checked_sub(gia)?;
    let mut giam_dan = menh_gia.to_vec();
    giam_dan.sort_by(|a, b| b.cmp(a));
    let mut xu = vec![];
    for c in giam_dan {
        while con >= c {
            xu.push(c);
            con -= c;
        }
    }
    (con == 0).then_some(xu)
}

fn main() {
    println!("{:?}", may_ban_ve(13, 50, &[1, 2, 5, 10, 20]).unwrap());
}
