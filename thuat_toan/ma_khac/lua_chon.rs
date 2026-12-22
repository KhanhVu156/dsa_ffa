fn sap_xep_lua_chon(a: &mut [i32]) {
    let (n, mut so_sanh, mut doi_cho) = (a.len(), 0, 0);
    for i in 0..n - 1 {
        let mut m = i;
        for j in i + 1..n {
            so_sanh += 1;
            if a[j] < a[m] {
                m = j;
            }
        }
        if m != i {
            a.swap(i, m);
            doi_cho += 1;
        }
        for v in a.iter() {
            print!("{} ", v);
        }
        println!(" {}", (m != i) as u8);
    }
    println!("{} {}", so_sanh, doi_cho);
}

fn main() {
    let mut a = [8, 3, 5, 1, 9, 2];
    sap_xep_lua_chon(&mut a);
}
