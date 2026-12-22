struct CoCaro {
    hang: Vec<Vec<usize>>,
    so_nut: u32,
}

type Ban = Vec<Option<bool>>;

impl CoCaro {
    fn new(k: usize) -> Self {
        let mut hang = vec![];
        for r in 0..k {
            hang.push((0..k).map(|c| r * k + c).collect());
            hang.push((0..k).map(|c| c * k + r).collect());
        }
        hang.push((0..k).map(|i| i * k + i).collect());
        hang.push((0..k).map(|i| i * k + k - 1 - i).collect());
        CoCaro { hang, so_nut: 0 }
    }

    fn diem_dung(&self, b: &Ban, sau: u32) -> Option<f64> {
        for h in &self.hang {
            for (p, diem) in [(true, 1.0), (false, -1.0)] {
                if h.iter().all(|&i| b[i] == Some(p)) {
                    return Some(diem);
                }
            }
        }
        if b.iter().all(|o| o.is_some()) {
            return Some(0.0);
        }
        if sau > 0 {
            return None;
        }
        let mo = |doi_thu| self.hang.iter().filter(|h| h.iter().all(|&i| b[i] != Some(doi_thu))).count() as f64;
        Some((mo(false) - mo(true)) / (self.hang.len() + 1) as f64)
    }

    fn alpha_beta(&mut self, b: &mut Ban, la_x: bool, sau: u32, cat: bool, mut alpha: f64, mut beta: f64) -> f64 {
        self.so_nut += 1;
        if let Some(diem) = self.diem_dung(b, sau) {
            return diem;
        }
        let mut tot: f64 = if la_x { -2.0 } else { 2.0 };
        for i in 0..b.len() {
            if b[i].is_some() {
                continue;
            }
            b[i] = Some(la_x);
            let v = self.alpha_beta(b, !la_x, sau - 1, cat, alpha, beta);
            b[i] = None;
            if la_x {
                tot = tot.max(v);
                alpha = alpha.max(tot);
            } else {
                tot = tot.min(v);
                beta = beta.min(tot);
            }
            if cat && beta <= alpha {
                break;
            }
        }
        tot
    }
}

fn main() {
    for cat in [false, true] {
        let mut g = CoCaro::new(4);
        let v = g.alpha_beta(&mut vec![None; 16], true, 3, cat, -2.0, 2.0);
        println!("{:.4} {}", v, g.so_nut);
    }
}
