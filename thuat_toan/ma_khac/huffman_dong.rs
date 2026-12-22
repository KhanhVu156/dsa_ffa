use std::cmp::Reverse;
use std::collections::{BTreeMap, BinaryHeap};

enum Nut {
    La(char),
    Trong(usize, usize),
}

fn gan(cay: &[Nut], u: usize, tien_to: String, ma: &mut BTreeMap<char, String>) {
    match cay[u] {
        Nut::La(c) => {
            ma.insert(c, tien_to);
        }
        Nut::Trong(a, b) => {
            gan(cay, a, format!("{tien_to}0"), ma);
            gan(cay, b, format!("{tien_to}1"), ma);
        }
    }
}

fn main() {
    let van_ban = "học học nữa học mãi, cấu trúc dữ liệu và giải thuật";
    let mut tan_so = BTreeMap::new();
    for c in van_ban.chars() {
        *tan_so.entry(c).or_insert(0) += 1;
    }

    let (mut cay, mut dong) = (vec![], BinaryHeap::new());
    for (&c, &f) in &tan_so {
        dong.push(Reverse((f, cay.len())));
        cay.push(Nut::La(c));
    }
    while dong.len() > 1 {
        let Reverse((f1, a)) = dong.pop().unwrap();
        let Reverse((f2, b)) = dong.pop().unwrap();
        dong.push(Reverse((f1 + f2, cay.len())));
        cay.push(Nut::Trong(a, b));
    }

    let mut ma = BTreeMap::new();
    gan(&cay, cay.len() - 1, String::new(), &mut ma);
    for m in ma.values() {
        print!("{} ", m);
    }
    let so_bit: usize = ma.iter().map(|(c, m)| tan_so[c] * m.len()).sum();
    println!("\n{} {}", so_bit, 8 * van_ban.len());
}
