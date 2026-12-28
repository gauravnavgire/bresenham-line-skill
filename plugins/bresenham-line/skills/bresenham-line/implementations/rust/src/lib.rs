//! Bresenham's line algorithm: integer-only grid lines for all octants.
//! Reference implementation for the bresenham-line skill (no dependencies).
//!
//! ```
//! let pts: Vec<(i32, i32)> = bresenham::Line::new((0, 0), (8, 3)).collect();
//! assert_eq!(pts, [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 2), (6, 2), (7, 3), (8, 3)]);
//! ```

/// Iterator over every cell from `start` to `end`, both endpoints included.
#[derive(Debug, Clone)]
pub struct Line {
    x: i32,
    y: i32,
    x1: i32,
    y1: i32,
    dx: i64,
    dy: i64,
    sx: i32,
    sy: i32,
    err: i64,
    done: bool,
}

impl Line {
    pub fn new(start: (i32, i32), end: (i32, i32)) -> Self {
        let (x0, y0) = start;
        let (x1, y1) = end;
        // i64 so the widest i32 spans cannot overflow
        let dx = (x1 as i64 - x0 as i64).abs();
        let dy = -(y1 as i64 - y0 as i64).abs();
        Line {
            x: x0,
            y: y0,
            x1,
            y1,
            dx,
            dy,
            sx: if x0 < x1 { 1 } else { -1 },
            sy: if y0 < y1 { 1 } else { -1 },
            err: dx + dy,
            done: false,
        }
    }
}

impl Iterator for Line {
    type Item = (i32, i32);

    fn next(&mut self) -> Option<Self::Item> {
        if self.done {
            return None;
        }
        let p = (self.x, self.y);
        if self.x == self.x1 && self.y == self.y1 {
            self.done = true;
            return Some(p);
        }
        let e2 = 2 * self.err;
        if e2 > self.dy {
            // step x (strict: exact ties stay on the major axis)
            self.err += self.dy;
            self.x += self.sx;
        }
        if e2 < self.dx {
            // step y
            self.err += self.dx;
            self.y += self.sy;
        }
        Some(p)
    }
}

/// Convenience: collect the line into a `Vec`.
pub fn line(start: (i32, i32), end: (i32, i32)) -> Vec<(i32, i32)> {
    Line::new(start, end).collect()
}

/// First blocking cell strictly between the endpoints, or `None` when the view is clear.
pub fn first_blocker(
    start: (i32, i32),
    end: (i32, i32),
    mut is_blocked: impl FnMut(i32, i32) -> bool,
) -> Option<(i32, i32)> {
    Line::new(start, end)
        .filter(|&p| p != start && p != end)
        .find(|&(x, y)| is_blocked(x, y))
}

pub fn has_line_of_sight(start: (i32, i32), end: (i32, i32), is_blocked: impl FnMut(i32, i32) -> bool) -> bool {
    first_blocker(start, end, is_blocked).is_none()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn worked_example() {
        assert_eq!(line((0, 0), (8, 3)), [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 2), (6, 2), (7, 3), (8, 3)]);
    }

    #[test]
    fn single_point() {
        assert_eq!(line((2, 2), (2, 2)), [(2, 2)]);
    }
}
