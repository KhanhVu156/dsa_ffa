#[derive(Clone, Copy)]
struct Mau {
    x: [f64; 2],
    nhan: bool,
}

enum Nut {
    La(bool),
    Chia { cot: usize, nguong: f64, trai: Box<Nut>, phai: Box<Nut> },
}

fn gini(mot: usize, n: usize) -> f64 {
    let p = mot as f64 / n as f64;
    1.0 - p * p - (1.0 - p) * (1.0 - p)
}

fn xay_cay(mau: &[Mau], do_sau: u32) -> Nut {
    let (n, mot) = (mau.len(), mau.iter().filter(|m| m.nhan).count());
    let da_so = if 2 * mot == n { mau[0].nhan } else { 2 * mot > n };
    if mot == 0 || mot == n || do_sau == 0 {
        return Nut::La(da_so);
    }
    let (mut tot, mut chia) = (f64::MAX, None);
    for cot in 0..2 {
        let mut cap: Vec<_> = mau.iter().map(|m| (m.x[cot], m.nhan)).collect();
        cap.sort_by(|a, b| a.0.total_cmp(&b.0));
        let mut trai = 0;
        for i in 1..n {
            trai += cap[i - 1].1 as usize;
            if cap[i - 1].0 == cap[i].0 {
                continue;
            }
            let g = (i as f64 * gini(trai, i) + (n - i) as f64 * gini(mot - trai, n - i)) / n as f64;
            if g < tot - 1e-12 {
                tot = g;
                chia = Some((cot, (cap[i - 1].0 + cap[i].0) / 2.0));
            }
        }
    }
    let Some((cot, nguong)) = chia else { return Nut::La(da_so) };
    let (trai, phai): (Vec<_>, Vec<_>) = mau.iter().partition(|m| m.x[cot] <= nguong);
    Nut::Chia {
        cot,
        nguong,
        trai: Box::new(xay_cay(&trai, do_sau - 1)),
        phai: Box::new(xay_cay(&phai, do_sau - 1)),
    }
}

fn du_doan(cay: &Nut, x: &[f64; 2]) -> bool {
    match cay {
        Nut::La(nhan) => *nhan,
        Nut::Chia { cot, nguong, trai, phai } => du_doan(if x[*cot] <= *nguong { trai } else { phai }, x),
    }
}

fn do_chinh_xac(cay: &Nut, mau: &[Mau]) -> f64 {
    mau.iter().filter(|m| du_doan(cay, &m.x) == m.nhan).count() as f64 / mau.len() as f64
}

fn main() {
    let mau: Vec<Mau> = (0..300)
        .map(|i| {
            let a = ((i * i * 7 + i * 31) % 101) as f64 / 10.0;
            let b = ((i * i * 3 + i * 57) % 103) as f64 / 10.0;
            let trong_hinh_tron = (a - 5.0).powi(2) + (b - 5.0).powi(2) < 9.0;
            Mau { x: [a, b], nhan: trong_hinh_tron != (i % 10 == 3) }
        })
        .collect();
    let (hoc, thu) = mau.split_at(200);
    for do_sau in [1, 2, 4, 20] {
        let cay = xay_cay(hoc, do_sau);
        println!("{} {:.3} {:.3}", do_sau, do_chinh_xac(&cay, hoc), do_chinh_xac(&cay, thu));
    }
}
