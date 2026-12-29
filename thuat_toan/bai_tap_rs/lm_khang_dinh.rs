use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let window: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = lines.next().unwrap().trim().as_bytes();
    let b = lines.next().unwrap().trim().as_bytes();
    let (mut passed, mut pending, mut failed) = (0, 0, Vec::new());
    for i in (0..a.len()).filter(|&i| a[i] == b'1') {
        let cycles = i + window[0]..=i + window[1];
        if cycles.clone().any(|j| b.get(j) == Some(&b'1')) {
            passed += 1;
        } else if *cycles.end() >= a.len() {
            pending += 1;
        } else {
            failed.push(i.to_string());
        }
    }
    println!("{passed} {} {pending}", failed.len());
    if !failed.is_empty() {
        println!("FAIL {}", failed.join(" "));
    } else if pending > 0 {
        println!("PENDING");
    } else {
        println!("{}", if passed > 0 { "PASS" } else { "VACUOUS" });
    }
}
