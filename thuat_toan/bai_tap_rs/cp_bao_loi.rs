use std::io;

type Point = (i64, i64);

fn cross(a: Point, b: Point, c: Point) -> i64 {
    (b.0 - a.0) * (c.1 - a.1) - (b.1 - a.1) * (c.0 - a.0)
}

fn half(points: impl Iterator<Item = Point>) -> Vec<Point> {
    let mut hull: Vec<Point> = Vec::new();
    for p in points {
        while let [.., a, b] = hull[..] {
            if cross(a, b, p) > 0 {
                break;
            }
            hull.pop();
        }
        hull.push(p);
    }
    hull.pop();
    hull
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    let mut points: Vec<Point> = v.chunks_exact(2).map(|p| (p[0], p[1])).collect();
    points.sort_unstable();
    let mut fence = half(points.iter().copied());
    fence.extend(half(points.iter().rev().copied()));
    let next = fence.iter().cycle().skip(1);
    let area: i64 = fence.iter().zip(next).map(|(a, b)| a.0 * b.1 - a.1 * b.0).sum();
    println!("{} {area}", fence.len());
}
