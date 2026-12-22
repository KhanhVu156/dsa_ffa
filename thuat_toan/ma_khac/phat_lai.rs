struct BoNhoPhatLai {
    a: Vec<i32>,
    vt: usize,
    so: usize,
}

impl BoNhoPhatLai {
    fn new(n: usize) -> Self {
        BoNhoPhatLai { a: vec![0; n], vt: 0, so: 0 }
    }

    fn them(&mut self, x: i32) {
        self.a[self.vt] = x;
        self.vt = (self.vt + 1) % self.a.len();
        self.so = (self.so + 1).min(self.a.len());
    }

    fn theo_thoi_gian(&self) -> Vec<i32> {
        let n = self.a.len();
        let bat_dau = if self.so == n { self.vt } else { 0 };
        (0..self.so).map(|i| self.a[(bat_dau + i) % n]).collect()
    }
}

fn main() {
    let mut b = BoNhoPhatLai::new(5);
    for i in 1..=8 {
        b.them(i);
    }
    println!("{:?}\n{:?}", b.a, b.theo_thoi_gian());
}
