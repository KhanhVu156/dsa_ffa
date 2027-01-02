use std::io::*;

fn choose(n: u64, k: u64) -> u64 {
    (0..k).fold(1, |c, i| c * (n - i) / (i + 1))
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    for line in text.lines().skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let differ = |x, y| w[1].chars().zip(w[2].chars()).filter(|p| *p == (x, y)).count() as u64;
        let (helped, broke) = (differ('1', '0'), differ('0', '1'));
        let m = helped + broke;
        let mut bottom = 1u64 << m;
        let mut top = (2 * (helped.max(broke)..=m).map(|i| choose(m, i)).sum::<u64>()).min(bottom);
        while top % 2 == 0 && bottom % 2 == 0 {
            (top, bottom) = (top / 2, bottom / 2);
        }
        let p = if bottom == 1 { top.to_string() } else { format!("{top}/{bottom}") };
        let verdict = if 20 * top >= bottom {
            "REMOVE"
        } else if helped > broke {
            "KEEP"
        } else {
            "HARMFUL"
        };
        println!("{} +{helped} -{broke} {p} {verdict}", w[0]);
    }
}
