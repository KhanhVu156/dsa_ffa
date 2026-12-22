use std::collections::{BTreeMap, BTreeSet};

type XungDot = BTreeMap<&'static str, BTreeSet<&'static str>>;

fn xep(i: usize, so_ca: u32, xung_dot: &XungDot, ca: &mut BTreeMap<&'static str, u32>) -> bool {
    let Some((mon, ke)) = xung_dot.iter().nth(i) else {
        return true;
    };
    for c in 1..=so_ca {
        if ke.iter().all(|m| ca.get(m) != Some(&c)) {
            ca.insert(mon, c);
            if xep(i + 1, so_ca, xung_dot, ca) {
                return true;
            }
            ca.remove(mon);
        }
    }
    false
}

fn main() {
    let dang_ky = [
        ("An", ["Toán", "Lý"]),
        ("Bình", ["Lý", "Hoá"]),
        ("Chi", ["Toán", "Hoá"]),
        ("Dũng", ["Văn", "Sử"]),
        ("Em", ["Sử", "Toán"]),
    ];
    let mut xung_dot = XungDot::new();
    for (_sinh_vien, [a, b]) in dang_ky {
        xung_dot.entry(a).or_default().insert(b);
        xung_dot.entry(b).or_default().insert(a);
    }
    let mut so_ca = 1;
    while !xep(0, so_ca, &xung_dot, &mut BTreeMap::new()) {
        so_ca += 1;
    }
    println!("{}", so_ca);
}
