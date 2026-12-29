use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<Vec<i64>> =
        input.lines().map(|l| l.split_whitespace().map(|x| x.parse().unwrap()).collect()).collect();
    let add = &lines[0];
    let mut shared = 0;
    let mut threads = vec![(0, 0); add.len()]; // (step, register)
    for t in lines[1].iter().map(|t| *t as usize - 1) {
        let (step, register) = &mut threads[t];
        match step {
            0 => *register = shared,
            1 => *register += add[t],
            _ => shared = *register,
        }
        *step += 1;
    }
    println!("{shared} {}", add.iter().sum::<i64>());
}
