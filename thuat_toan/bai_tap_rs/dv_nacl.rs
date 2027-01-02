use std::io;

fn range(s: &str) -> std::ops::RangeInclusive<u32> {
    let (a, b) = s.split_once('-').unwrap();
    a.parse().unwrap()..=b.parse().unwrap()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().split_whitespace().next().unwrap().parse().unwrap();
    let rules: Vec<Vec<&str>> = lines.by_ref().take(n).map(|l| l.split_whitespace().collect()).collect();
    let acl = |way: &str, port: u32| {
        rules
            .iter()
            .filter(|r| r[0] == way && range(r[3]).contains(&port))
            .min_by_key(|r| r[1].parse::<u32>().unwrap())
            .is_some_and(|r| r[2] == "allow")
    };
    let group: Vec<_> = lines.next().unwrap().split_whitespace().map(range).collect();
    for line in lines.filter(|l| !l.is_empty()) {
        let (client, server) = line.split_once(' ').unwrap();
        let (client, server) = (client.parse().unwrap(), server.trim().parse().unwrap());
        let verdict = if !acl("in", server) {
            "ACL IN"
        } else if !group.iter().any(|g| g.contains(&server)) {
            "SECURITY GROUP"
        } else if !acl("out", client) {
            "ACL OUT"
        } else {
            "OK"
        };
        println!("{verdict}");
    }
}
