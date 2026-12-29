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
        Reading {
            name: b[..8].try_into().unwrap(),
            id: u16::from_le_bytes([b[8], b[9]]),
            value: i32::from_le_bytes(b[12..].try_into().unwrap()),
        }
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
    match CStr::from_bytes_until_nul(&r.name) {
        Ok(name) => println!("{} {} {}", name.to_str().unwrap(), r.id, r.value),
        Err(_) => println!("BAD NAME"),
    }
}
