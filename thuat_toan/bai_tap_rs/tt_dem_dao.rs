use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut map: Vec<Vec<u8>> = input.split_whitespace().skip(2).map(|r| r.bytes().collect()).collect();
    let (mut count, mut largest) = (0, 0);
    for i in 0..map.len() {
        for j in 0..map[0].len() {
            let (mut stack, mut size) = (vec![(i, j)], 0);
            while let Some((x, y)) = stack.pop() {
                if map.get(x).and_then(|r| r.get(y)) != Some(&b'#') {
                    continue;
                }
                map[x][y] = b'.';
                size += 1;
                // Below 0 wraps to a huge index, which get() turns into None.
                stack.extend([(x + 1, y), (x.wrapping_sub(1), y), (x, y + 1), (x, y.wrapping_sub(1))]);
            }
            count += (size > 0) as u32;
            largest = largest.max(size);
        }
    }
    println!("{count} {largest}");
}
