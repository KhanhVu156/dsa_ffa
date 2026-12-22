use std::cmp::Reverse;
use std::collections::{BTreeMap, BinaryHeap};

#[derive(PartialEq, Eq, PartialOrd, Ord)]
enum Nut {
    La(char),
    Trong(Box<Nut>, Box<Nut>),
}

fn gan_ma(g: &Nut, tien_to: String, ma: &mut BTreeMap<char, String>) {
    match g {
        Nut::La(c) => {
            ma.insert(*c, if tien_to.is_empty() { "0".into() } else { tien_to });
        }
        Nut::Trong(trai, phai) => {
            gan_ma(trai, format!("{tien_to}0"), ma);
            gan_ma(phai, format!("{tien_to}1"), ma);
        }
    }
}

fn main() {
    let s = "cau truc du lieu va giai thuat";
    let mut tan_suat = BTreeMap::new();
    for c in s.chars() {
        *tan_suat.entry(c).or_insert(0) += 1;
    }

    let mut dong: BinaryHeap<_> = tan_suat.iter().map(|(&c, &f)| Reverse((f, Nut::La(c)))).collect();
    while dong.len() > 1 {
        let Reverse((f1, a)) = dong.pop().unwrap();
        let Reverse((f2, b)) = dong.pop().unwrap();
        dong.push(Reverse((f1 + f2, Nut::Trong(Box::new(a), Box::new(b)))));
    }

    let mut ma = BTreeMap::new();
    gan_ma(&dong.pop().unwrap().0 .1, String::new(), &mut ma);
    let so_bit: usize = s.chars().map(|c| ma[&c].len()).sum();
    println!("{} {}", so_bit, ma.len());
}
