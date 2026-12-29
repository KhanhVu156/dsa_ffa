use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines().map(|l| l.split_whitespace().collect::<Vec<_>>());
    let s: usize = lines.next().unwrap()[0].parse().unwrap();
    let stock: HashMap<&str, &str> = lines.by_ref().take(s).map(|p| (p[0], p[1])).collect();
    let mut silent = true;
    for request in lines {
        let reply = match request[..] {
            ["-", ..] | [] => continue,
            [_, "tools/list", ..] => "result stock_lookup".to_string(),
            [_, "tools/call", "stock_lookup", code] => match stock.get(code) {
                Some(n) => format!("result isError=false {n} units"),
                None => format!("result isError=true unknown product {code}"),
            },
            [_, "tools/call", ..] => "error -32602".to_string(),
            _ => "error -32601".to_string(),
        };
        silent = false;
        println!("{} {reply}", request[0]);
    }
    if silent {
        println!("SILENT");
    }
}
