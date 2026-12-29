use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let ids: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let mut status = vec!["UNTESTED"; ids.len()];
    let mut unknown = Vec::new();
    for line in lines.skip(1) {
        let mut words = line.split_whitespace();
        let (name, verdict) = (words.next().unwrap(), words.next().unwrap());
        for id in words {
            match ids.iter().position(|x| *x == id) {
                Some(i) if verdict == "fail" => status[i] = "FAIL",
                Some(i) if status[i] == "UNTESTED" => status[i] = "PASS",
                Some(_) => {}
                None => unknown.push(format!("UNKNOWN {id} {name}")),
            }
        }
    }
    for (id, s) in ids.iter().zip(status) {
        println!("{id} {s}");
    }
    for line in unknown {
        println!("{line}");
    }
}
