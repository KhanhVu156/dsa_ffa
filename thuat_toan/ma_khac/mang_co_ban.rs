fn tim_max(a: &[i32]) -> (i32, usize) {
    let (mut best, mut vi_tri) = (a[0], 0);
    for i in 1..a.len() {
        if a[i] > best {
            best = a[i];
            vi_tri = i;
        }
    }
    (best, vi_tri)
}

fn tim_min(a: &[i32]) -> i32 {
    let mut best = a[0];
    for &v in a {
        if v < best {
            best = v;
        }
    }
    best
}

fn dem_am(a: &[i32]) -> usize {
    a.iter().filter(|&&v| v < 0).count()
}

fn dao_nguoc_tai_cho(a: &mut [i32]) {
    let (mut i, mut j) = (0, a.len() - 1);
    while i < j {
        a.swap(i, j);
        i += 1;
        j -= 1;
    }
}

fn main() {
    let mut a = [3, -1, 7, 0, -5, 9, 2];
    let (lon_nhat, vi_tri) = tim_max(&a);
    println!("{} {}", lon_nhat, vi_tri);
    println!("{}\n{}", tim_min(&a), dem_am(&a));
    dao_nguoc_tai_cho(&mut a);
    for v in a {
        print!("{} ", v);
    }
    println!();
}
