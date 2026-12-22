type MaTran = Vec<Vec<u64>>;
const MOD: u64 = 1_000_000_007;

fn nhan_mod(a: &MaTran, b: &MaTran) -> MaTran {
    let mut c = vec![vec![0; b[0].len()]; a.len()];
    for i in 0..a.len() {
        for k in 0..b.len() {
            for j in 0..b[0].len() {
                c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD;
            }
        }
    }
    c
}

fn truy_hoi(he_so: &[u64], dau: &[u64], n: u64) -> u64 {
    let k = he_so.len();
    if n < k as u64 {
        return dau[n as usize] % MOD;
    }
    let mut t = vec![vec![0; k]; k];
    let mut r = t.clone();
    t[0] = he_so.to_vec();
    for i in 0..k {
        r[i][i] = 1;
        if i > 0 {
            t[i][i - 1] = 1;
        }
    }
    let mut e = n - k as u64 + 1;
    while e > 0 {
        if e & 1 == 1 {
            r = nhan_mod(&r, &t);
        }
        t = nhan_mod(&t, &t);
        e >>= 1;
    }
    r[0].iter().zip(dau.iter().rev()).fold(0, |s, (a, b)| (s + a * b) % MOD)
}

fn main() {
    for n in [10, 100, 1_000_000_000_000_000_000] {
        println!("{}", truy_hoi(&[1, 1], &[0, 1], n));
    }
}
