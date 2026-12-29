use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (longest, p, price) = (v[1], v[2], v[3]);
    let mut total = 0;
    for image in v[4..].chunks(2) {
        let side = image[0].max(image[1]);
        let fit = |x: u64| if side > longest { (x * longest / side).max(1) } else { x };
        let (w, h) = (fit(image[0]), fit(image[1]));
        let t = w.div_ceil(p) * h.div_ceil(p);
        total += t;
        println!("{w} {h} {t}");
    }
    println!("{total} {:.6}", (total * price) as f64 / 1e6);
}
