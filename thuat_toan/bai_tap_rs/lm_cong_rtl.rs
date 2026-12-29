use std::io;

struct Port {
    name: String,
    way: &'static str,
    width: u32,
}

fn parse(line: &str) -> Option<Port> {
    let code = line.split("//").next().unwrap().trim();
    let (way, rest) = match code.strip_prefix("input") {
        Some(rest) => ("in", rest),
        None => ("out", code.strip_prefix("output")?),
    };
    let (width, name) = match rest.split_once('[') {
        Some((_, tail)) => {
            let (range, name) = tail.split_once(']')?;
            let (msb, lsb) = range.split_once(':')?;
            let (msb, lsb): (u32, u32) = (msb.trim().parse().ok()?, lsb.trim().parse().ok()?);
            (msb.abs_diff(lsb) + 1, name)
        }
        None => (1, rest.split_whitespace().last()?),
    };
    Some(Port { name: name.trim().trim_end_matches(',').trim().to_string(), way, width })
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let spec: Vec<Vec<&str>> = lines.by_ref().take(n).map(|l| l.split_whitespace().collect()).collect();
    let code: Vec<Port> = lines.filter_map(parse).collect();
    let mut out = Vec::new();
    for row in &spec {
        let Some(port) = code.iter().find(|p| p.name == row[0]) else {
            out.push(format!("{} MISSING", row[0]));
            continue;
        };
        if port.way != row[1] {
            out.push(format!("{} DIR {}", row[0], port.way));
        }
        if port.width != row[2].parse().unwrap() {
            out.push(format!("{} WIDTH {}", row[0], port.width));
        }
    }
    out.extend(
        code.iter().filter(|p| spec.iter().all(|r| r[0] != p.name)).map(|p| format!("{} EXTRA", p.name)),
    );
    println!("{}", if out.is_empty() { "MATCH".to_string() } else { out.join("\n") });
}
