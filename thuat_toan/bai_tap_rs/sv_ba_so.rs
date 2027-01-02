use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut rows: Vec<Vec<i32>> = vec![];
    for line in text.lines().skip(1) {
        let (name, times) = line.split_once(' ').unwrap();
        let t: Vec<i32> = times
            .split(' ')
            .map(|x| x.split(':').fold(0, |m, p| m * 60 + p.parse::<i32>().unwrap()))
            .collect();
        let row: Vec<i32> = t.windows(2).map(|w| w[1] - w[0]).collect();
        println!("{name} {} {} {}", row[0], row[1], row[2]);
        rows.push(row);
    }
    let change: Vec<String> = rows[0]
        .iter()
        .zip(&rows[rows.len() - 1])
        .map(|(a, b)| b - a)
        .map(|c| if c > 0 { format!("+{c}") } else { c.to_string() })
        .collect();
    println!("CHANGE {}", change.join(" "));
}
