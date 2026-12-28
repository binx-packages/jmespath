// The same work as speed.bx, with the crate jmespath.
use std::{collections::HashMap, env, fs, hint::black_box, time::Instant};

fn us(what: &str, times: u32, mut work: impl FnMut()) {
    let mut best = f64::MAX;
    for _ in 0..5 {
        let start = Instant::now();
        for _ in 0..times {
            work();
        }
        best = best.min(start.elapsed().as_nanos() as f64 / 1000.0 / times as f64);
    }
    println!("{what}~Rust~{best}");
}

fn main() {
    let dir = env::args().nth(1).unwrap();
    let mut texts = HashMap::new();
    let mut values = HashMap::new();
    for name in ["small", "large"] {
        let text = fs::read_to_string(format!("{dir}/{name}.json")).unwrap();
        let value = jmespath::Rcvar::new(jmespath::Variable::from_json(&text).unwrap());
        texts.insert(name, text);
        values.insert(name, value);
    }
    for line in fs::read_to_string(format!("{dir}/questions.txt")).unwrap().lines() {
        let (name, question) = line.split_once('|').unwrap();
        let query = jmespath::compile(question).unwrap();
        let value = &values[name];
        us(&format!("{name}: {question}"), if name == "small" { 5000 } else { 20 }, || {
            // `search` turns the document into another one each time, also when it is
            // one of its own (about 1 ms here): this is what `search` calls after that.
            let mut context = jmespath::Context::new(question, &jmespath::DEFAULT_RUNTIME);
            black_box(jmespath::interpret(value, query.as_ast(), &mut context).unwrap());
        });
    }

    let long = "sort_by(orders[?paid && total > `50` && city != 'Laval'], &total)[-5:].{id: id, total: total, first: lines[0].item}";
    for (one, times) in [("shop.address.city", 2000), (long, 500)] {
        us(&format!("read: {one}"), times, || {
            black_box(jmespath::compile(one).unwrap());
        });
    }
    let question = "orders[?city == 'Laval'].total";
    let query = jmespath::compile(question).unwrap();
    us(&format!("from text to text: {question}"), 5, || {
        let value = jmespath::Variable::from_json(&texts["large"]).unwrap();
        let found = query.search(jmespath::Rcvar::new(value)).unwrap();
        black_box(serde_json::to_string(&found).unwrap());
    });
}
