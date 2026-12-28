// Answers the questions of make.py: a line with [document, question], a line with JSON or `!`.
use std::io::{BufRead, stdin};

fn main() {
    for line in stdin().lock().lines() {
        let (document, question): (serde_json::Value, String) = serde_json::from_str(&line.unwrap()).unwrap();
        let found = jmespath::compile(&question).and_then(|q| q.search(&document));
        match found {
            Ok(value) => println!("{}", serde_json::to_string(&value).unwrap()),
            Err(_) => println!("!"),
        }
    }
}
