use std::io::*;

fn parts(path: &str) -> Vec<&str> {
    let mut stack = vec![];
    for p in path.split('/') {
        match p {
            ".." => {
                stack.pop();
            }
            "" | "." => {}
            _ => stack.push(p),
        }
    }
    stack
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let base = lines.next().unwrap();
    let root = parts(base);
    for path in lines.skip(1) {
        let whole = if path.starts_with('/') { path.to_string() } else { format!("{base}/{path}") };
        let full = parts(&whole);
        let verdict = match full.strip_prefix(root.as_slice()) {
            None => "OUTSIDE",
            Some([".git" | ".github", ..]) => "PROTECTED",
            Some(_) => "ALLOW",
        };
        println!("{verdict} /{}", full.join("/"));
    }
}
