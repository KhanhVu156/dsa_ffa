fn sap_xep_doi_cho(a: &mut [i32]) {
    let (n, mut so_sanh, mut tong_doi) = (a.len(), 0, 0);
    for i in 0..n - 1 {
        let mut doi = 0;
        for j in i + 1..n {
            so_sanh += 1;
            if a[j] < a[i] {
                a.swap(i, j);
                doi += 1;
            }
        }
        tong_doi += doi;
        for v in a.iter() {
            print!("{} ", v);
        }
        println!(" {}", doi);
    }
    println!("{} {}", so_sanh, tong_doi);
}

fn main() {
    let mut a = [8, 3, 5, 1, 9, 2];
    sap_xep_doi_cho(&mut a);
}
