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
        let next = (self.tail + 1) % N;
        if next == self.head {
            return Err(x);
        }
        self.data[self.tail] = x;
        self.tail = next;
        Ok(())
    }

    fn pop(&mut self) -> Option<u8> {
        if self.head == self.tail {
            return None;
        }
        let x = self.data[self.head];
        self.head = (self.head + 1) % N;
        Some(x)
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut queue = Queue::<8>::new();
    let mut lost = 0;
    for line in input.lines().skip(1) {
        if let Some(x) = line.strip_prefix("RX ") {
            lost += queue.push(x.trim().parse().unwrap()).is_err() as u32;
        } else {
            match queue.pop() {
                Some(x) => println!("{x}"),
                None => println!("none"),
            }
        }
    }
    println!("lost {lost}");
}
