use std::io;

struct Queue<const N: usize> {
    data: [u8; N],
    head: usize, // next to read
    tail: usize, // next to write
}

impl<const N: usize> Queue<N> {
    const fn new() -> Self {
        Queue { data: [0; N], head: 0, tail: 0 }
    }

    // Err gives the byte back when the queue is full.
    fn push(&mut self, x: u8) -> Result<(), u8> {
        todo!()
    }

    fn pop(&mut self) -> Option<u8> {
        todo!()
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut queue = Queue::<8>::new();
    let mut lost = 0;
    for line in input.lines().skip(1) {
        // RX x: push, count lost bytes. GET: pop and print.
    }
    println!("lost {lost}");
}
