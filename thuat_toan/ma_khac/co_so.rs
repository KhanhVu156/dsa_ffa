fn sap_xep_co_so(a: &mut Vec<u32>) {
    let lon_nhat = *a.iter().max().unwrap();
    let mut exp = 1;
    while lon_nhat / exp > 0 {
        let mut thung: Vec<Vec<u32>> = vec![vec![]; 10];
        for &v in a.iter() {
            thung[(v / exp % 10) as usize].push(v);
        }
        *a = thung.concat();
        for v in a.iter() {
            print!("{} ", v);
        }
        println!();
        exp *= 10;
    }
}

fn main() {
    let mut a = vec![329, 457, 657, 839, 436, 720, 355];
    sap_xep_co_so(&mut a);
}
