use std::f64::consts::TAU;

type Phuc = (f64, f64);

fn nhan(a: Phuc, b: Phuc) -> Phuc {
    (a.0 * b.0 - a.1 * b.1, a.0 * b.1 + a.1 * b.0)
}

fn fft(a: &[Phuc], nghich: bool) -> Vec<Phuc> {
    let n = a.len();
    if n == 1 {
        return a.to_vec();
    }
    let chan: Vec<Phuc> = a.iter().step_by(2).copied().collect();
    let le: Vec<Phuc> = a.iter().skip(1).step_by(2).copied().collect();
    let (chan, le) = (fft(&chan, nghich), fft(&le, nghich));
    let dau = if nghich { TAU } else { -TAU };
    let mut kq = vec![(0.0, 0.0); n];
    for k in 0..n / 2 {
        let (sin, cos) = (dau * k as f64 / n as f64).sin_cos();
        let w = nhan((cos, sin), le[k]);
        kq[k] = (chan[k].0 + w.0, chan[k].1 + w.1);
        kq[k + n / 2] = (chan[k].0 - w.0, chan[k].1 - w.1);
    }
    kq
}

fn nhan_da_thuc(p: &[i64], q: &[i64]) -> Vec<i64> {
    let can = p.len() + q.len() - 1;
    let n = can.next_power_of_two();
    let doi = |a: &[i64]| {
        let mut x: Vec<Phuc> = a.iter().map(|&v| (v as f64, 0.0)).collect();
        x.resize(n, (0.0, 0.0));
        fft(&x, false)
    };
    let tich: Vec<Phuc> = doi(p).into_iter().zip(doi(q)).map(|(a, b)| nhan(a, b)).collect();
    fft(&tich, true)[..can].iter().map(|z| (z.0 / n as f64).round() as i64).collect()
}

fn main() {
    let tron = |x: f64| (x * 1000.0).round() / 1000.0 + 0.0;
    for (thuc, ao) in fft(&[1, 1, 1, 1, 0, 0, 0, 0].map(|x| (x as f64, 0.0)), false) {
        println!("{:.3} {:.3}", tron(thuc), tron(ao));
    }
    println!("{:?}", nhan_da_thuc(&[1, 2, 3], &[4, 5]));
}
