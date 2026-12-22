fn sap_xep_tron(a: &[i32], so_sanh: &mut usize, nghich_the: &mut usize) -> Vec<i32> {
    if a.len() <= 1 {
        return a.to_vec();
    }
    let giua = a.len().div_ceil(2);
    let trai = sap_xep_tron(&a[..giua], so_sanh, nghich_the);
    let phai = sap_xep_tron(&a[giua..], so_sanh, nghich_the);
    let mut kq = Vec::with_capacity(a.len());
    let (mut i, mut j) = (0, 0);
    while i < trai.len() && j < phai.len() {
        *so_sanh += 1;
        if trai[i] <= phai[j] {
            kq.push(trai[i]);
            i += 1;
        } else {
            *nghich_the += trai.len() - i;
            kq.push(phai[j]);
            j += 1;
        }
    }
    kq.extend_from_slice(&trai[i..]);
    kq.extend_from_slice(&phai[j..]);
    kq
}

fn main() {
    let (mut so_sanh, mut nghich_the) = (0, 0);
    let kq = sap_xep_tron(&[38, 27, 43, 3, 9, 82, 10], &mut so_sanh, &mut nghich_the);
    println!("{:?}\n{} {}", kq, so_sanh, nghich_the);
}
