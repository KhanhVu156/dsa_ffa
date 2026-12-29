use std::ffi::CStr;
use std::io;

#[repr(C)]
struct Reading {
    name: [u8; 8],
    id: u16,
    value: i32,
}

// C inserts 2 bytes of padding before value.
const _: () = assert!(size_of::<Reading>() == 16);

impl Reading {
    fn from_bytes(b: &[u8; 16]) -> Self {
        todo!()
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let hex = input.trim();
    let mut b = [0; 16];
    for (i, x) in b.iter_mut().enumerate() {
        *x = u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).unwrap();
    }
    let r = Reading::from_bytes(&b);
    println!("{} {}", r.id, r.value);
}
