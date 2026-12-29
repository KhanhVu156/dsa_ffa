use std::io;

enum Command {
    Forward(i32),
    Left,
    Right,
    Jump { x: i32, y: i32 },
}

fn parse(line: &str) -> Option<Command> {
    let mut it = line.split_whitespace();
    let kind = it.next()?;
    let mut num = || it.next()?.parse().ok();
    Some(match kind {
        "F" => Command::Forward(num()?),
        "L" => Command::Left,
        "R" => Command::Right,
        "J" => Command::Jump { x: num()?, y: num()? },
        _ => return None,
    })
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (mut x, mut y, mut dir) = (0, 0, 0);
    for cmd in input.lines().skip(1).filter_map(parse) {
        match cmd {
            Command::Forward(n) => {
                let (dx, dy) = [(0, 1), (1, 0), (0, -1), (-1, 0)][dir];
                x += dx * n;
                y += dy * n;
            }
            Command::Left => dir = (dir + 3) % 4,
            Command::Right => dir = (dir + 1) % 4,
            Command::Jump { x: nx, y: ny } => (x, y) = (nx, ny),
        }
    }
    println!("{x} {y} {}", ["N", "E", "S", "W"][dir]);
}
