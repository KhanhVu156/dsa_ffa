use std::io;

type Point = (i64, i64);

fn nearest(p: Point, points: &[Point], among: impl Iterator<Item = usize>) -> Vec<usize> {
    let mut v: Vec<usize> = among.collect();
    v.sort_by_key(|&i| ((points[i].0 - p.0).pow(2) + (points[i].1 - p.1).pow(2), i));
    v
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (c, n, q, probe) = (v[0] as usize, v[1] as usize, v[2] as usize, v[3] as usize);
    let points: Vec<Point> = v[4..].chunks(2).map(|p| (p[0], p[1])).collect();
    let (centres, rest) = points.split_at(c);
    let (vectors, queries) = rest.split_at(n);
    let cluster: Vec<usize> = vectors.iter().map(|&x| nearest(x, centres, 0..c)[0]).collect();
    let mut right = 0;
    for &p in queries {
        let mut opened = nearest(p, centres, 0..c);
        opened.truncate(probe);
        let inside = nearest(p, vectors, (0..n).filter(|&i| opened.contains(&cluster[i])));
        let found = inside.first().map_or(-1, |&i| i as i64);
        let best = nearest(p, vectors, 0..n)[0] as i64;
        right += u32::from(found == best);
        println!("{found} {best} {}", inside.len());
    }
    println!("{right}/{q}");
}
