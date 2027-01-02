use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let (w, k) = lines.next().unwrap().split_once(' ').unwrap();
    let (w, k): (i64, usize) = (w.parse().unwrap(), k.parse().unwrap());
    let mut recent: HashMap<&str, VecDeque<(i64, &str)>> = HashMap::new();
    let (mut flagged, mut quiet) = (HashSet::new(), true);
    for line in lines.skip(1) {
        let f: Vec<&str> = line.split_whitespace().collect();
        let (t, ip, user): (i64, &str, &str) = (f[0].parse().unwrap(), f[1], f[2]);
        if f[3] == "ok" {
            if flagged.contains(ip) {
                quiet = false;
                println!("COMPROMISED {user} {t}");
            }
            continue;
        }
        let queue = recent.entry(ip).or_default();
        queue.push_back((t, user));
        while queue[0].0 <= t - w {
            queue.pop_front();
        }
        let users: BTreeSet<&str> = queue.iter().map(|e| e.1).collect();
        if users.len() >= k && flagged.insert(ip) {
            quiet = false;
            println!("{t} {ip} {}", users.into_iter().collect::<Vec<_>>().join(" "));
        }
    }
    if quiet {
        println!("QUIET");
    }
}
