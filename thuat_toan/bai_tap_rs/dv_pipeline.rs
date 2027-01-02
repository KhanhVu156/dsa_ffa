use std::collections::HashMap;
use std::io;

struct Job<'a> {
    name: &'a str,
    minutes: u32,
    pass: bool,
    needs: Vec<&'a str>,
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut jobs = Vec::new();
    for line in input.lines().skip(1).filter(|l| !l.is_empty()) {
        let p: Vec<&str> = line.split_whitespace().collect();
        jobs.push(Job {
            name: p[0],
            minutes: p[1].parse().unwrap(),
            pass: p[2] == "pass",
            needs: p[3..].to_vec(),
        });
    }
    // start, end, state; repeat until every job is settled
    let mut done: HashMap<&str, (u32, u32, &str)> = HashMap::new();
    while done.len() < jobs.len() {
        for job in &jobs {
            let Some(before) = job.needs.iter().map(|n| done.get(n).copied()).collect::<Option<Vec<_>>>()
            else {
                continue;
            };
            let result = if before.iter().any(|b| b.2 != "PASS") {
                (0, 0, "SKIPPED")
            } else {
                let start = before.iter().map(|b| b.1).max().unwrap_or(0);
                (start, start + job.minutes, if job.pass { "PASS" } else { "FAIL" })
            };
            done.insert(job.name, result);
        }
    }
    for job in &jobs {
        match done[job.name] {
            (_, _, "SKIPPED") => println!("{} SKIPPED", job.name),
            (start, end, state) => println!("{} {start}-{end} {state}", job.name),
        }
    }
    println!("TOTAL {}", done.values().map(|d| d.1).max().unwrap_or(0));
}
