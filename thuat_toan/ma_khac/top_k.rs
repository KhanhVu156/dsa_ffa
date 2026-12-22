fn top_k_lua_chon(a: &mut [i32], k: usize) -> usize {
    let mut so_sanh = 0;
    for i in 0..k {
        let mut m = i;
        for j in i + 1..a.len() {
            so_sanh += 1;
            if a[j] > a[m] {
                m = j;
            }
        }
        a.swap(i, m);
    }
    so_sanh
}

fn main() {
    let k = 5;
    let mut diem: Vec<i32> = (1..=1000).map(|i| i * 7919 % 10007).collect();

    let mut a = diem.clone();
    let so_sanh = top_k_lua_chon(&mut a, k);
    println!("{:?} {}", &a[..k], so_sanh);

    diem.sort_by(|x, y| y.cmp(x));
    println!("{:?}", &diem[..k]);
}
