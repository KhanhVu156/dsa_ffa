fn tim_kiem_tuan_tu(a: &[i32], x: i32) -> (Option<usize>, usize) {
    for (i, &v) in a.iter().enumerate() {
        if v == x {
            return (Some(i), i + 1);
        }
    }
    (None, a.len())
}

fn so_sanh_trung_binh(a: &[i32]) -> f64 {
    let tong: usize = a.iter().map(|&x| tim_kiem_tuan_tu(a, x).1).sum();
    tong as f64 / a.len() as f64
}

fn main() {
    let a: Vec<i32> = (0..1000).collect();
    let (vi_tri, so_sanh) = tim_kiem_tuan_tu(&a, 700);
    println!("{} {}", vi_tri.map_or(-1, |i| i as i32), so_sanh);
    println!("{:.1}", so_sanh_trung_binh(&a));
}
