const N: usize = 8;
const C: [[u32; N]; N] = [
    [0, 12, 29, 22, 13, 24, 31, 18],
    [12, 0, 19, 30, 25, 27, 17, 21],
    [29, 19, 0, 15, 28, 33, 20, 26],
    [22, 30, 15, 0, 16, 11, 34, 23],
    [13, 25, 28, 16, 0, 14, 32, 19],
    [24, 27, 33, 11, 14, 0, 21, 15],
    [31, 17, 20, 34, 32, 21, 0, 13],
    [18, 21, 26, 23, 19, 15, 13, 0],
];

struct NhanhCan {
    c_min: u32,
    ky_luc: u32,
    so_nut: u32,
    x: Vec<usize>,
    tot_nhat: Vec<usize>,
}

impl NhanhCan {
    fn thu(&mut self, f: u32) {
        self.so_nut += 1;
        let (k, cuoi) = (self.x.len(), *self.x.last().unwrap());
        if k == N {
            let tong = f + C[cuoi][0];
            if tong < self.ky_luc {
                self.ky_luc = tong;
                self.tot_nhat = self.x.clone();
            }
            return;
        }
        for j in 1..N {
            if self.x.contains(&j) {
                continue;
            }
            let f_moi = f + C[cuoi][j];
            if f_moi + (N - k) as u32 * self.c_min < self.ky_luc {
                self.x.push(j);
                self.thu(f_moi);
                self.x.pop();
            }
        }
    }
}

fn held_karp() -> u32 {
    let vo_cuc = u32::MAX / 2;
    let mut dp = vec![[vo_cuc; N]; 1 << N];
    dp[1][0] = 0;
    for tap in 1..1 << N {
        for i in 0..N {
            for j in 1..N {
                if tap >> j & 1 == 0 {
                    let moi = tap | 1 << j;
                    dp[moi][j] = dp[moi][j].min(dp[tap][i] + C[i][j]);
                }
            }
        }
    }
    (1..N).map(|i| dp[(1 << N) - 1][i] + C[i][0]).min().unwrap()
}

fn main() {
    let c_min = *C.iter().flatten().filter(|&&c| c > 0).min().unwrap();
    let mut b = NhanhCan { c_min, ky_luc: u32::MAX, so_nut: 0, x: vec![0], tot_nhat: vec![] };
    b.thu(0);
    b.tot_nhat.push(0);
    println!("{} {}\n{:?}\n{}", b.ky_luc, b.so_nut, b.tot_nhat, held_karp());
}
