use std::io;

struct Board<'a> {
    rows: Vec<&'a [u8]>,
    column: Vec<bool>,
    down: Vec<bool>,
    up: Vec<bool>,
}

impl Board<'_> {
    fn place(&mut self, r: usize) -> u32 {
        let n = self.rows.len();
        if r == n {
            return 1;
        }
        let mut count = 0;
        for c in 0..n {
            let (d, u) = (r + n - c, r + c);
            if self.rows[r][c] == b'#' || self.column[c] || self.down[d] || self.up[u] {
                continue;
            }
            (self.column[c], self.down[d], self.up[u]) = (true, true, true);
            count += self.place(r + 1);
            (self.column[c], self.down[d], self.up[u]) = (false, false, false);
        }
        count
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let rows: Vec<&[u8]> = input.split_whitespace().skip(1).map(str::as_bytes).collect();
    let n = rows.len();
    let mut board =
        Board { rows, column: vec![false; n], down: vec![false; 2 * n + 1], up: vec![false; 2 * n + 1] };
    println!("{}", board.place(0));
}
