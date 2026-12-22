struct BanCo {
    n: usize,
    x: Vec<usize>,
    cot: Vec<bool>,
    cheo1: Vec<bool>,
    cheo2: Vec<bool>,
    so_nut: usize,
    loi_giai: Vec<Vec<usize>>,
}

impl BanCo {
    fn new(n: usize) -> Self {
        BanCo {
            n,
            x: vec![],
            cot: vec![false; n],
            cheo1: vec![false; 2 * n],
            cheo2: vec![false; 2 * n],
            so_nut: 0,
            loi_giai: vec![],
        }
    }

    fn danh_dau(&mut self, i: usize, j: usize, v: bool) {
        self.cot[j] = v;
        self.cheo1[i + j] = v;
        self.cheo2[i + self.n - j] = v;
    }

    fn dat(&mut self, i: usize) {
        self.so_nut += 1;
        if i == self.n {
            self.loi_giai.push(self.x.clone());
            return;
        }
        for j in 0..self.n {
            if !self.cot[j] && !self.cheo1[i + j] && !self.cheo2[i + self.n - j] {
                self.x.push(j + 1);
                self.danh_dau(i, j, true);
                self.dat(i + 1);
                self.danh_dau(i, j, false);
                self.x.pop();
            }
        }
    }
}

fn main() {
    let mut b = BanCo::new(8);
    b.dat(0);
    println!("{} {}", b.loi_giai.len(), b.so_nut);
    println!("{:?}", b.loi_giai[0]);
}
