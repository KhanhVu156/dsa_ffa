use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let rows: Vec<Vec<&str>> =
        input.lines().filter(|l| !l.is_empty()).map(|l| l.split_whitespace().collect()).collect();
    let p: usize = rows[0][0].parse().unwrap();
    let c: usize = rows[0][1].parse().unwrap();
    let labels: HashMap<&str, &[&str]> = rows[1..=p].iter().map(|r| (r[0], &r[1..])).collect();
    let policies = &rows[p + 1..=p + c];
    let matches = |selector: &str, pod: &str| selector == "*" || labels[pod].contains(&selector);
    let side = |pod: &str, direction: &str, peer: &str, port: &str| {
        let mut closed = false;
        for policy in policies.iter().filter(|x| x[1] == direction && matches(x[0], pod)) {
            closed = true;
            if matches(policy[2], peer) && (policy[3] == "*" || policy[3] == port) {
                return true;
            }
        }
        !closed
    };
    for r in &rows[p + c + 1..] {
        let (src, dst, port) = (r[0], r[1], r[2]);
        let verdict = if src == dst {
            "ALLOW"
        } else if !side(src, "out", dst, port) {
            "BLOCKED EGRESS"
        } else if !side(dst, "in", src, port) {
            "BLOCKED INGRESS"
        } else {
            "ALLOW"
        };
        println!("{verdict}");
    }
}
