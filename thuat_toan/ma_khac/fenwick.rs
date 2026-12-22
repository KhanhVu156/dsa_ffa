struct CayFenwick {
    t: Vec<i32>,
}

impl CayFenwick {
    fn new(a: &[i32]) -> Self {
        let mut f = CayFenwick { t: vec![0; a.len() + 1] };
        for (i, &x) in a.iter().enumerate() {
            f.cong(i, x);
        }
        f
    }

    fn cong(&mut self, i: usize, delta: i32) {
        let mut i = i + 1;
        while i < self.t.len() {
            self.t[i] += delta;
            i += i & i.wrapping_neg();
        }
    }

    fn tien_to(&self, mut i: usize) -> i32 {
        let mut s = 0;
        while i > 0 {
            s += self.t[i];
            i &= i - 1;
        }
        s
    }

    fn tong_doan(&self, l: usize, r: usize) -> i32 {
        self.tien_to(r + 1) - self.tien_to(l)
    }
}

struct CayPhanDoan {
    n: usize,
    t: Vec<i32>,
}

impl CayPhanDoan {
    fn new(a: &[i32]) -> Self {
        let n = a.len();
        let mut t = vec![0; n];
        t.extend(a);
        for i in (1..n).rev() {
            t[i] = t[2 * i] + t[2 * i + 1];
        }
        CayPhanDoan { n, t }
    }

    fn gan(&mut self, i: usize, x: i32) {
        let mut i = i + self.n;
        self.t[i] = x;
        while i > 1 {
            i /= 2;
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1];
        }
    }

    fn tong_doan(&self, l: usize, r: usize) -> i32 {
        let (mut s, mut l, mut r) = (0, l + self.n, r + self.n + 1);
        while l < r {
            if l % 2 == 1 {
                s += self.t[l];
                l += 1;
            }
            if r % 2 == 1 {
                r -= 1;
                s += self.t[r];
            }
            l /= 2;
            r /= 2;
        }
        s
    }
}

fn main() {
    let a = [5, 2, 9, -3, 5, 20, 10, -7, 2, 3];
    let (mut f, mut p) = (CayFenwick::new(&a), CayPhanDoan::new(&a));
    println!("{:?}", &f.t[1..]);
    println!("{} {}", f.tong_doan(2, 6), p.tong_doan(2, 6));
    f.cong(4, 100 - a[4]);
    p.gan(4, 100);
    println!("{} {}", f.tong_doan(2, 6), p.tong_doan(2, 6));
}
