use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let today: i64 = lines.next().unwrap().parse().unwrap();
    let (mut due, mut later) = (vec![], vec![]);
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let (exposed, kev, auto, total) = (w[2] == "yes", w[3] == "yes", w[4] == "yes", w[5] == "total");
        let (days, triage) = match (exposed, kev, auto, total) {
            (true, true, _, true) | (false, true, true, true) => (3, true),
            (true, true, true, false) | (true, false, true, true) => (3, false),
            (true, false, false, false) | (false, false, true, _) => (60, false),
            (false, false, false, _) => {
                later.push(w[0]);
                continue;
            }
            _ => (14, false),
        };
        due.push((w[1].parse::<i64>().unwrap() + days, w[0], triage));
    }
    due.sort();
    later.sort();
    for (day, name, triage) in due {
        let late = if day < today { " OVERDUE" } else { "" };
        println!("{name} DUE {day}{}{late}", if triage { " TRIAGE" } else { "" });
    }
    for name in later {
        println!("{name} NEXT UPGRADE");
    }
}
