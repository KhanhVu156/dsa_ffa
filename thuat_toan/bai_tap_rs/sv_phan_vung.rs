use std::collections::*;
use std::io::*;

fn steps(edges: &[(&str, &str)], start: &str, goal: &str, without: &str) -> Option<u32> {
    let mut seen = HashSet::from([start]);
    let mut todo = VecDeque::from([(start, 0)]);
    while let Some((here, far)) = todo.pop_front() {
        if here == goal {
            return Some(far);
        }
        for (_, b) in edges.iter().filter(|e| e.0 == here && e.1 != without) {
            if seen.insert(b) {
                todo.push_back((b, far + 1));
            }
        }
    }
    None
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut edges: Vec<(&str, &str)> = text.lines().skip(1).map(|l| l.split_once(' ').unwrap()).collect();
    let (start, goal) = edges.pop().unwrap();
    let Some(best) = steps(&edges, start, goal, "") else {
        println!("ISOLATED");
        return;
    };
    let zones: BTreeSet<&str> =
        edges.iter().flat_map(|e| [e.0, e.1]).filter(|z| *z != start && *z != goal).collect();
    let watch: Vec<&str> = zones.into_iter().filter(|z| steps(&edges, start, goal, z).is_none()).collect();
    println!("STEPS {best}");
    println!("WATCH {}", if watch.is_empty() { "none".into() } else { watch.join(" ") });
}
