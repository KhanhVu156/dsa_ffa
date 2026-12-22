use std::collections::HashMap;

fn chuan(s: &str) -> Vec<char> {
    let mut kq: Vec<char> = s.to_lowercase().chars().filter(|c| !c.is_whitespace()).collect();
    kq.sort();
    kq
}

fn la_dao_chu(a: &str, b: &str) -> bool {
    chuan(a) == chuan(b)
}

fn nhom_dao_chu<'a>(tu: &[&'a str]) -> Vec<Vec<&'a str>> {
    let mut vi_tri = HashMap::new();
    let mut nhom: Vec<Vec<&str>> = vec![];
    for w in tu {
        let i = *vi_tri.entry(chuan(w)).or_insert(nhom.len());
        if i == nhom.len() {
            nhom.push(vec![]);
        }
        nhom[i].push(w);
    }
    nhom
}

fn main() {
    println!("{}", la_dao_chu("Listen", "Silent") as u8);
    for nhom in nhom_dao_chu(&["eat", "tea", "tan", "ate", "nat", "bat"]) {
        println!("{}", nhom.join(" "));
    }
}
