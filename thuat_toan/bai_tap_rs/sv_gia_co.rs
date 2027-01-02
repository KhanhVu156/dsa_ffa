use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let want: Vec<(&str, &str)> = lines.by_ref().take(n).map(|l| l.split_once('=').unwrap()).collect();
    let (mut section, mut have) = ("", HashMap::new());
    for line in lines.skip(1).map(str::trim) {
        if line.starts_with('[') {
            section = line;
        } else if section == "[Service]" && !line.is_empty() && !line.starts_with('#') {
            let (key, value) = line.split_once('=').unwrap();
            have.insert(key, value);
        }
    }
    let mut good = 0;
    for (key, value) in &want {
        let now = have.get(key).copied().unwrap_or("missing");
        if now == *value {
            good += 1;
            println!("OK {key}");
        } else {
            println!("FIX {key} {now} -> {value}");
        }
    }
    println!("{good}/{}", want.len());
}
