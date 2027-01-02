use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let pages: Vec<(&str, Vec<&str>)> = text
        .lines()
        .skip(1)
        .filter_map(|l| l.split_once(':'))
        .map(|(p, l)| (p, l.split_whitespace().collect()))
        .collect();
    let index: HashMap<&str, usize> = pages.iter().enumerate().map(|(i, p)| (p.0, i)).collect();
    let mut seen = HashSet::new();
    let mut todo = vec!["AGENTS.md"];
    while let Some(page) = todo.pop() {
        if let Some(&i) = index.get(page)
            && seen.insert(page)
        {
            todo.extend(&pages[i].1);
        }
    }
    let mut out = vec![];
    for (p, links) in pages.iter().filter(|p| seen.contains(p.0)) {
        out.extend(links.iter().filter(|l| !index.contains_key(*l)).map(|l| format!("DEAD {p} {l}")));
    }
    out.extend(pages.iter().filter(|p| !seen.contains(p.0)).map(|p| format!("LOST {}", p.0)));
    println!("{}", if out.is_empty() { "OK".into() } else { out.join("\n") });
}
