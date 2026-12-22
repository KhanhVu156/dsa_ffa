struct HangDoiVong {
    a: Vec<i32>,
    dau: usize,
    so: usize,
}

impl HangDoiVong {
    fn new(n: usize) -> Self {
        HangDoiVong { a: vec![0; n], dau: 0, so: 0 }
    }

    fn them(&mut self, x: i32) -> bool {
        let n = self.a.len();
        if self.so == n {
            return false;
        }
        self.a[(self.dau + self.so) % n] = x;
        self.so += 1;
        true
    }

    fn lay(&mut self) -> Option<i32> {
        if self.so == 0 {
            return None;
        }
        let x = self.a[self.dau];
        self.dau = (self.dau + 1) % self.a.len();
        self.so -= 1;
        Some(x)
    }

    fn in_ra(&self) {
        println!("{} {}", self.dau, self.so);
    }
}

fn main() {
    let mut q = HangDoiVong::new(5);
    for x in 1..=6 {
        q.them(x);
        q.in_ra();
    }
    q.lay();
    q.in_ra();
    q.them(6);
    q.in_ra();
}
