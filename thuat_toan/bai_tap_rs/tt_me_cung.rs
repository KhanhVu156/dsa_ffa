use std::collections::VecDeque;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut maze: Vec<Vec<u8>> = input.split_whitespace().skip(2).map(|r| r.bytes().collect()).collect();
    let start =
        maze.iter().enumerate().find_map(|(i, r)| Some((i, r.iter().position(|c| *c == b'S')?))).unwrap();
    let mut queue = VecDeque::from([(start, 0)]);
    while let Some(((x, y), steps)) = queue.pop_front() {
        match maze.get(x).and_then(|r| r.get(y)) {
            None | Some(b'#') => continue,
            Some(b'E') => return println!("{steps}"),
            _ => maze[x][y] = b'#', // visited
        }
        for next in [(x + 1, y), (x.wrapping_sub(1), y), (x, y + 1), (x, y.wrapping_sub(1))] {
            queue.push_back((next, steps + 1));
        }
    }
    println!("-1");
}
