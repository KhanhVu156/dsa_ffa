use std::io;

enum Command {
    Forward(i32),
    Left,
    Right,
    Jump { x: i32, y: i32 },
}

fn parse(line: &str) -> Option<Command> {
    todo!()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (mut x, mut y, mut dir) = (0, 0, 0);
    for cmd in input.lines().skip(1).filter_map(parse) {
        match cmd {
            Command::Forward(n) => todo!(),
            Command::Left => todo!(),
            Command::Right => todo!(),
            Command::Jump { x, y } => todo!(),
        }
    }
    println!("{x} {y} {}", ["N", "E", "S", "W"][dir]);
}
