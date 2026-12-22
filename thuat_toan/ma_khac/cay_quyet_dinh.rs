use std::collections::BTreeMap;

type Mau = [&'static str; 3];
const TEN: [&str; 2] = ["thời tiết", "gió"];
const NHAN: usize = 2;

fn nhom_theo(mau: &[Mau], cot: usize) -> BTreeMap<&'static str, Vec<Mau>> {
    let mut nhom: BTreeMap<_, Vec<Mau>> = BTreeMap::new();
    for m in mau {
        nhom.entry(m[cot]).or_default().push(*m);
    }
    nhom
}

fn gini(mau: &[Mau]) -> f64 {
    let n = mau.len() as f64;
    1.0 - nhom_theo(mau, NHAN).values().map(|g| (g.len() as f64 / n).powi(2)).sum::<f64>()
}

fn gini_chia(mau: &[Mau], cot: usize) -> f64 {
    let n = mau.len() as f64;
    nhom_theo(mau, cot).values().map(|g| g.len() as f64 / n * gini(g)).sum()
}

fn xay(mau: &[Mau], thuoc_tinh: &[usize], muc: usize) {
    let nhan = nhom_theo(mau, NHAN);
    let tot = thuoc_tinh.iter().copied().min_by(|&a, &b| gini_chia(mau, a).total_cmp(&gini_chia(mau, b)));
    match tot {
        Some(cot) if nhan.len() > 1 => {
            let con_lai: Vec<_> = thuoc_tinh.iter().copied().filter(|&a| a != cot).collect();
            for (gia_tri, g) in nhom_theo(mau, cot) {
                print!("\n{}{} = {}", "    ".repeat(muc), TEN[cot], gia_tri);
                xay(&g, &con_lai, muc + 1);
            }
        }
        _ => {
            let da_so = nhan.iter().max_by_key(|(_, g)| g.len()).unwrap().0;
            print!(" → {}", da_so);
        }
    }
}

fn main() {
    let mau = [
        ["nắng", "nhẹ", "có"],
        ["nắng", "mạnh", "không"],
        ["mây", "nhẹ", "có"],
        ["mây", "mạnh", "có"],
        ["mưa", "nhẹ", "không"],
        ["mưa", "mạnh", "không"],
        ["nắng", "nhẹ", "có"],
        ["mưa", "mạnh", "không"],
    ];
    xay(&mau, &[0, 1], 0);
    println!();
}
