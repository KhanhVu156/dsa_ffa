use core::fmt::{self, Write};
use std::io;

struct LineBuf {
    data: [u8; 16],
    len: usize,
}

impl Write for LineBuf {
    fn write_str(&mut self, s: &str) -> fmt::Result {
        todo!()
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines().skip(1) {
        let (name, value) = line.split_once(' ').unwrap();
        let value: i32 = value.trim().parse().unwrap();
        let mut buf = LineBuf { data: [0; 16], len: 0 };
        let full = write!(buf, "{name}={value}").is_err();
        println!("{}", str::from_utf8(&buf.data[..buf.len]).unwrap());
    }
}
