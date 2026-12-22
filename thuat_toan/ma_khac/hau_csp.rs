struct Csp<F: Fn(usize, usize, usize, usize) -> bool> {
    mien: Vec<Vec<usize>>,
    lang_gieng: Vec<Vec<usize>>,
    hop_le: F,
    gan: Vec<Option<usize>>,
    so_nut: usize,
    so_loi_giai: usize,
}

impl<F: Fn(usize, usize, usize, usize) -> bool> Csp<F> {
    fn nhat_quan(&self, x: usize, a: usize) -> bool {
        self.lang_gieng[x].iter().all(|&y| match self.gan[y] {
            Some(b) => (self.hop_le)(x, a, y, b),
            None => true,
        })
    }

    fn thu(&mut self) {
        self.so_nut += 1;
        let Some(x) = self.gan.iter().position(|g| g.is_none()) else {
            self.so_loi_giai += 1;
            return;
        };
        for a in self.mien[x].clone() {
            if self.nhat_quan(x, a) {
                self.gan[x] = Some(a);
                self.thu();
                self.gan[x] = None;
            }
        }
    }
}

fn main() {
    let n = 8;
    let mut csp = Csp {
        mien: vec![(0..n).collect(); n],
        lang_gieng: (0..n).map(|i| (0..n).filter(|&j| j != i).collect()).collect(),
        hop_le: |x, a, y, b| a != b && x.abs_diff(y) != a.abs_diff(b),
        gan: vec![None; n],
        so_nut: 0,
        so_loi_giai: 0,
    };
    csp.thu();
    println!("{} {}", csp.so_loi_giai, csp.so_nut);
}
