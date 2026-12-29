use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (level, s, m) = (v[0], v[1] as usize, v[2]);
    let frames = &v[3..];
    let mut turn: Option<(usize, usize, u32)> = None; // start, end of last sound, sound frames
    let mut silence = true;
    for i in 0..frames.len() + s {
        if frames.get(i).is_some_and(|e| *e >= level) {
            let (start, _, sounds) = turn.unwrap_or((i, i, 0));
            turn = Some((start, i + 1, sounds + 1));
        } else if let Some((start, last, sounds)) = turn
            && i + 1 - last == s
        {
            if sounds >= m {
                silence = false;
                println!("{} {} {}", start * 20, last * 20, (i + 1).min(frames.len()) * 20);
            }
            turn = None;
        }
    }
    if silence {
        println!("SILENCE");
    }
}
