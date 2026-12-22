const EPS: f64 = 1e-5;

fn f(x: f64) -> f64 {
    x.powi(3) - x - 2.0
}

fn df(x: f64) -> f64 {
    3.0 * x * x - 1.0
}

fn thu_hep(mut a: f64, mut b: f64, chon: fn(f64, f64) -> f64) -> (f64, u32) {
    let mut k = 1;
    loop {
        let c = chon(a, b);
        if f(c).abs() < EPS {
            return (c, k);
        }
        if f(a) * f(c) < 0.0 {
            b = c;
        } else {
            a = c;
        }
        k += 1;
    }
}

fn newton_raphson(mut x: f64) -> (f64, u32) {
    let mut k = 0;
    while f(x).abs() >= EPS {
        x -= f(x) / df(x);
        k += 1;
    }
    (x, k)
}

fn day_cat(mut x0: f64, mut x1: f64) -> (f64, u32) {
    let mut k = 0;
    while f(x1).abs() >= EPS {
        (x0, x1) = (x1, x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0)));
        k += 1;
    }
    (x1, k)
}

fn main() {
    let chia_doi = thu_hep(1.0, 2.0, |a, b| (a + b) / 2.0);
    let day_cung = thu_hep(1.0, 2.0, |a, b| (a * f(b) - b * f(a)) / (f(b) - f(a)));
    for (x, k) in [chia_doi, day_cung, newton_raphson(2.0), day_cat(1.0, 2.0)] {
        println!("{:.4} {}", x, k);
    }
}
