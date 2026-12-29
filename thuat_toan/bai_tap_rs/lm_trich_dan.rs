use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap().to_lowercase();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let docs: Vec<Vec<&str>> = lines.by_ref().take(head[0]).map(|l| l.split_whitespace().collect()).collect();
    let mut good = true;
    for line in lines.take(head[1]) {
        let (number, quote) = line.split_once('|').unwrap();
        let number: usize = number.trim().parse().unwrap();
        let quote: Vec<&str> = quote.split_whitespace().collect();
        let has = |d: &Vec<&str>| !quote.is_empty() && d.windows(quote.len()).any(|w| w == quote);
        let say = if number == 0 {
            "UNCITED".to_string()
        } else if number > docs.len() {
            "NO_DOC".to_string()
        } else if has(&docs[number - 1]) {
            "OK".to_string()
        } else if let Some(i) = docs.iter().position(has) {
            format!("WRONG_DOC {}", i + 1)
        } else {
            "FAKE".to_string()
        };
        good &= say == "OK";
        println!("{say}");
    }
    println!("{}", if good { "ANSWER" } else { "REVIEW" });
}
