const NHAN: [&str; 2] = ["N", "V"];
const PI: [f64; 2] = [0.7, 0.3];
const A: [[f64; 2]; 2] = [[0.3, 0.7], [0.6, 0.4]];

fn phat(t: usize, tu: &str) -> f64 {
    match (NHAN[t], tu) {
        ("N", "tôi") => 0.4,
        ("N", "ăn") => 0.05,
        ("N", "cơm") => 0.4,
        ("V", "tôi") => 0.1,
        ("V", "ăn") => 0.5,
        ("V", "cơm") => 0.02,
        _ => 1e-12,
    }
}

fn viterbi(cau: &[&str]) -> (Vec<&'static str>, f64) {
    let mut f = [PI[0] * phat(0, cau[0]), PI[1] * phat(1, cau[0])];
    let mut truy_vet = vec![];
    for tu in &cau[1..] {
        let (mut moi, mut truoc) = ([0.0; 2], [0; 2]);
        for t in 0..2 {
            for s in 0..2 {
                let p = f[s] * A[s][t] * phat(t, tu);
                if p > moi[t] {
                    moi[t] = p;
                    truoc[t] = s;
                }
            }
        }
        f = moi;
        truy_vet.push(truoc);
    }
    let mut t = if f[0] >= f[1] { 0 } else { 1 };
    let xac_suat = f[t];
    let mut day = vec![NHAN[t]];
    for truoc in truy_vet.iter().rev() {
        t = truoc[t];
        day.push(NHAN[t]);
    }
    day.reverse();
    (day, xac_suat)
}

fn main() {
    let (day, xac_suat) = viterbi(&["tôi", "ăn", "cơm"]);
    println!("{} {:.5}", day.join(" "), xac_suat);
}
