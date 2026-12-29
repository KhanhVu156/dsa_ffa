use std::io;

fn unpad(b: &[u8], k: usize) -> Option<&[u8]> {
    let n = usize::from(*b.last()?);
    if !b.len().is_multiple_of(k) || !(1..=k).contains(&n) {
        return None;
    }
    let (data, pad) = b.split_at(b.len() - n);
    pad.iter().all(|&x| usize::from(x) == n).then_some(data)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (k, hex) = input.split_once('\n').unwrap();
    let hex = hex.trim();
    let b: Vec<u8> =
        (0..hex.len() / 2).map(|i| u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).unwrap()).collect();
    match unpad(&b, k.trim().parse().unwrap()) {
        None => println!("INVALID"),
        Some([]) => println!("0 -"),
        Some(data) => println!("{} {}", data.len(), &hex[..2 * data.len()].to_lowercase()),
    }
}
