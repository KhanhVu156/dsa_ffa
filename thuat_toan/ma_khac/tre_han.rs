const T: [i32; 6] = [3, 2, 1, 4, 3, 2];
const D: [i32; 6] = [6, 8, 9, 9, 10, 11];

fn tre_han_lon_nhat(thu_tu: &[usize]) -> i32 {
    let (mut tg, mut tre) = (0, 0);
    for &j in thu_tu {
        tg += T[j];
        tre = tre.max(tg - D[j]);
    }
    tre
}

fn vet_can(hv: &mut Vec<usize>, k: usize) -> i32 {
    if k == hv.len() {
        return tre_han_lon_nhat(hv);
    }
    let mut tot = i32::MAX;
    for i in k..hv.len() {
        hv.swap(k, i);
        tot = tot.min(vet_can(hv, k + 1));
        hv.swap(k, i);
    }
    tot
}

fn main() {
    let chien_luoc: [fn(usize) -> i32; 3] = [|j| D[j], |j| T[j], |j| D[j] - T[j]];
    for khoa in chien_luoc {
        let mut thu_tu: Vec<usize> = (0..T.len()).collect();
        thu_tu.sort_by_key(|&j| khoa(j));
        println!("{} {:?}", tre_han_lon_nhat(&thu_tu), thu_tu);
    }
    println!("{}", vet_can(&mut (0..T.len()).collect(), 0));
}
