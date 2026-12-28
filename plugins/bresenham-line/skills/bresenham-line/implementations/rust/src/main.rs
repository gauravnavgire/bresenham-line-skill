//! Test driver for tests/vectors.json (see tools/check_all.py). Reads commands on stdin.
use std::collections::HashSet;
use std::io::{self, BufRead};

fn main() {
    for raw in io::stdin().lock().lines() {
        let raw = raw.expect("read stdin");
        let t: Vec<&str> = raw.split_whitespace().collect();
        if t.is_empty() {
            continue;
        }
        let a: Vec<i32> = t[1..].iter().map(|v| v.parse().expect("integer")).collect();
        match t[0] {
            "line" => {
                let pts: Vec<String> = bresenham::Line::new((a[0], a[1]), (a[2], a[3]))
                    .map(|(x, y)| format!("{x},{y}"))
                    .collect();
                println!("{}", pts.join(" "));
            }
            "los" => {
                let walls: HashSet<(i32, i32)> =
                    (0..a[4] as usize).map(|i| (a[5 + 2 * i], a[6 + 2 * i])).collect();
                match bresenham::first_blocker((a[0], a[1]), (a[2], a[3]), |x, y| walls.contains(&(x, y))) {
                    Some((x, y)) => println!("blocked {x},{y}"),
                    None => println!("visible"),
                }
            }
            _ => {}
        }
    }
}
