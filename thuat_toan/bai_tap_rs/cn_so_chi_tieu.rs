use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut items: Vec<Option<(&str, i64)>> = Vec::new();
    for line in input.lines().skip(1) {
        let p: Vec<&str> = line.split_whitespace().collect();
        match p[0] {
            "ADD" => items.push(Some((p[1], p[2].parse().unwrap()))),
            "DEL" => {
                let id: usize = p[1].parse().unwrap();
                if let Some(item) = id.checked_sub(1).and_then(|i| items.get_mut(i)) {
                    *item = None;
                }
            }
            _ => {
                let chosen = items.iter().flatten().filter(|(group, _)| p[1] == "ALL" || p[1] == *group);
                println!("{}", chosen.map(|(_, money)| money).sum::<i64>());
            }
        }
    }
}
