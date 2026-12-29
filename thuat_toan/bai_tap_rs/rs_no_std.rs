use core::fmt::{self, Write};
use std::io;

struct LineBuf {
    data: [u8; 16],
    len: usize,
}

impl LineBuf {
    const fn new() -> Self {
        LineBuf { data: [0; 16], len: 0 }
    }

    fn as_bytes(&self) -> &[u8] {
        &self.data[..self.len]
    }
}

impl Write for LineBuf {
    fn write_str(&mut self, s: &str) -> fmt::Result {
        let n = s.len().min(self.data.len() - self.len);
        self.data[self.len..self.len + n].copy_from_slice(&s.as_bytes()[..n]);
        self.len += n;
        if n < s.len() { Err(fmt::Error) } else { Ok(()) }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines().skip(1) {
        let (name, value) = line.split_once(' ').unwrap();
        let value: i32 = value.trim().parse().unwrap();
        let mut buf = LineBuf::new();
        let mark = if write!(buf, "{name}={value}").is_err() { "+" } else { "" };
        println!("{}{mark}", str::from_utf8(buf.as_bytes()).unwrap());
    }
}
