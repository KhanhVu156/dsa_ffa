#[derive(Default)]
struct Dong {
    a: Vec<i32>,
}

impl Dong {
    fn them(&mut self, x: i32) {
        self.a.push(x);
        let mut i = self.a.len() - 1;
        while i > 0 && self.a[i] > self.a[(i - 1) / 2] {
            self.a.swap(i, (i - 1) / 2);
            i = (i - 1) / 2;
        }
    }

    fn lay(&mut self) -> Option<i32> {
        if self.a.is_empty() {
            return None;
        }
        let goc = self.a.swap_remove(0);
        day_xuong(&mut self.a, 0);
        Some(goc)
    }
}

fn day_xuong(a: &mut [i32], mut i: usize) -> u32 {
    let mut dem = 0;
    loop {
        let mut lon = i;
        for c in [2 * i + 1, 2 * i + 2] {
            if c < a.len() {
                dem += 1;
                if a[c] > a[lon] {
                    lon = c;
                }
            }
        }
        if lon == i {
            return dem;
        }
        a.swap(i, lon);
        i = lon;
    }
}

fn sap_xep_vun_dong(a: &mut [i32]) -> u32 {
    let mut dem = 0;
    for i in (0..a.len() / 2).rev() {
        dem += day_xuong(a, i);
    }
    for cuoi in (1..a.len()).rev() {
        a.swap(0, cuoi);
        dem += day_xuong(&mut a[..cuoi], 0);
    }
    dem
}

fn main() {
    let mut day = [3, 9, 2, 15, 7, 1, 20];
    let mut d = Dong::default();
    for x in day {
        d.them(x);
    }
    println!("{:?}", d.a);
    d.them(18);
    println!("{:?}", d.a);
    println!("{}", d.lay().unwrap());
    println!("{:?}", d.a);
    let so_sanh = sap_xep_vun_dong(&mut day);
    println!("{:?}\n{}", day, so_sanh);
}
