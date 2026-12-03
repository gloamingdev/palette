//! Preview for gloaming. Open with rust-analyzer running to see the semantic layer.
use std::collections::HashMap;
use std::fmt::{self, Display};

static GREETING: &str = "hello";
const LIMIT: usize = 3;

/// A point on the grid.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Point<T> {
    pub x: T,
    pub y: T,
}

pub enum Shape {
    Circle { radius: f64 },
    Square(f64),
    Empty,
}

pub type Grid = HashMap<(i32, i32), Shape>;

pub trait Area {
    fn area(&self) -> f64;
}

impl Area for Shape {
    fn area(&self) -> f64 {
        match self {
            Shape::Circle { radius } => 3.14 * radius * radius,
            Shape::Square(side) => side * side,
            Shape::Empty => 0.0,
        }
    }
}

impl<T: Display> Display for Point<T> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "({}, {})", self.x, self.y)
    }
}

macro_rules! square {
    ($x:expr) => {
        $x * $x
    };
}

fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

unsafe fn read_raw(ptr: *const i32) -> i32 {
    *ptr
}

async fn fetch(id: u32) -> Result<String, String> {
    if id > 10 {
        return Err(format!("no item {id}"));
    }
    Ok(GREETING.to_string())
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut total = 0usize;
    let value = 42;
    let read = unsafe { read_raw(&value) };
    for i in 0..LIMIT {
        total += square!(i) + read as usize;
    }
    let shapes = vec![Shape::Circle { radius: 1.0 }, Shape::Square(2.0), Shape::Empty];
    let sum: f64 = shapes.iter().map(|s| s.area()).sum();
    let p = Point { x: 1, y: 2 };
    let name = longest("gloaming", "dawn");
    let _future = fetch(1);
    let parsed: i32 = "7".parse()?;
    println!("{p} {name} {total} {sum} {parsed} {}", true && !false);
    Ok(())
}
