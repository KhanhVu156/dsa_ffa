use std::collections::HashMap;

fn mo_phong_cache(yeu_cau: &[char], k: usize, chien_luoc: &str, ban_dau: &[char]) -> u32 {
    let mut o = ban_dau.to_vec();
    let mut vao: HashMap<char, i64> = o.iter().enumerate().map(|(i, &p)| (p, i as i64 - k as i64)).collect();
    let mut dung = vao.clone();
    let mut dem: HashMap<char, i64> = o.iter().map(|&p| (p, 1)).collect();
    let mut truot = 0;
    for (t, &x) in yeu_cau.iter().enumerate() {
        *dem.entry(x).or_insert(0) += 1;
        if o.contains(&x) {
            dung.insert(x, t as i64);
            continue;
        }
        truot += 1;
        if o.len() == k && chien_luoc == "FWF" {
            o.clear();
        }
        if o.len() < k {
            o.push(x);
        } else {
            let diem = |p: char| match chien_luoc {
                "FIFO" => vao[&p],
                "LIFO" => -vao[&p],
                "LRU" => dung[&p],
                "LFU" => dem[&p],
                _ => yeu_cau[t + 1..].iter().position(|&y| y == p).map_or(i64::MIN, |i| -(i as i64)),
            };
            let i = (0..k).min_by_key(|&i| diem(o[i])).unwrap();
            o[i] = x;
        }
        vao.insert(x, t as i64);
        dung.insert(x, t as i64);
    }
    truot
}

fn main() {
    let yeu_cau: Vec<char> = "aadebbacfdeafbec".chars().collect();
    for c in ["FIFO", "LIFO", "LRU", "LFU", "LFD", "FWF"] {
        println!("{} {}", c, mo_phong_cache(&yeu_cau, 3, c, &['a', 'b', 'c']));
    }
}
