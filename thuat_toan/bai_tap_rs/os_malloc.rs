use std::collections::{BTreeMap, HashMap};
use std::io;

struct Heap {
    free: BTreeMap<usize, usize>,
} // address -> size

impl Heap {
    fn malloc(&mut self, size: usize) -> Option<usize> {
        let (&at, &room) = self.free.iter().find(|(_, room)| **room >= size)?;
        self.free.remove(&at);
        if room > size {
            self.free.insert(at + size, room - size);
        }
        Some(at)
    }

    fn release(&mut self, mut at: usize, mut size: usize) {
        if let Some(next) = self.free.remove(&(at + size)) {
            size += next;
        }
        if let Some((&before, &room)) = self.free.range(..at).next_back()
            && before + room == at
        {
            at = before;
            size += room;
        }
        self.free.insert(at, size);
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let size = lines.next().unwrap().split(' ').next().unwrap().parse().unwrap();
    let mut heap = Heap { free: BTreeMap::from([(0, size)]) };
    let mut used = HashMap::new();
    for line in lines {
        let p: Vec<&str> = line.split_whitespace().collect();
        if p[0] == "malloc" {
            let size = p[2].parse().unwrap();
            match heap.malloc(size) {
                Some(at) => {
                    used.insert(p[1], (at, size));
                    println!("{at}");
                }
                None => println!("-1"),
            }
        } else if let Some((at, size)) = used.remove(p[1]) {
            heap.release(at, size);
        }
    }
    println!("{}", heap.free.values().max().unwrap_or(&0));
}
