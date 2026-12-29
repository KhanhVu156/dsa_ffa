use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let rows: Vec<&[u8]> = input.split_whitespace().skip(2).map(str::as_bytes).collect();
    let mut ways = vec![0u128; rows[0].len()];
    ways[0] = 1;
    for row in rows {
        for (j, cell) in row.iter().enumerate() {
            if *cell == b'#' {
                ways[j] = 0;
            } else if j > 0 {
                ways[j] += ways[j - 1];
            }
        }
    }
    println!("{}", ways[ways.len() - 1]);
}
