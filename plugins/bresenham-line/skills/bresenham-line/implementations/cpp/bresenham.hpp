// Bresenham's line algorithm: integer-only grid lines for all octants.
// Reference implementation for the bresenham-line skill (C++17, header-only).
//
//   bresenham::line(0, 0, 8, 3) -> (0,0) (1,0) (2,1) (3,1) (4,1) (5,2) (6,2) (7,3) (8,3)
#pragma once
#include <cstdint>
#include <cstdlib>
#include <optional>
#include <type_traits>
#include <vector>

namespace bresenham {

struct Point {
    int x;
    int y;
    bool operator==(const Point& o) const { return x == o.x && y == o.y; }
};

// Call visit(x, y) for every cell from (x0, y0) to (x1, y1), both endpoints included.
// If visit returns bool, returning false stops the walk early.
template <typename Visit>
void for_each(int x0, int y0, int x1, int y1, Visit&& visit) {
    // 64-bit error term so the widest int spans cannot overflow
    const std::int64_t dx = std::llabs(static_cast<std::int64_t>(x1) - x0);
    const int sx = x0 < x1 ? 1 : -1;
    const std::int64_t dy = -std::llabs(static_cast<std::int64_t>(y1) - y0);
    const int sy = y0 < y1 ? 1 : -1;
    std::int64_t err = dx + dy;
    int x = x0, y = y0;
    for (;;) {
        if constexpr (std::is_same_v<decltype(visit(x, y)), bool>) {
            if (!visit(x, y)) return;
        } else {
            visit(x, y);
        }
        if (x == x1 && y == y1) return;
        const std::int64_t e2 = 2 * err;
        if (e2 > dy) { err += dy; x += sx; }  // step x (strict: exact ties stay on the major axis)
        if (e2 < dx) { err += dx; y += sy; }  // step y
    }
}

inline std::vector<Point> line(int x0, int y0, int x1, int y1) {
    std::vector<Point> out;
    for_each(x0, y0, x1, y1, [&](int x, int y) { out.push_back({x, y}); });
    return out;
}

// First blocking cell strictly between the endpoints, or nullopt when the view is clear.
template <typename IsBlocked>
std::optional<Point> first_blocker(int x0, int y0, int x1, int y1, IsBlocked&& is_blocked) {
    std::optional<Point> hit;
    for_each(x0, y0, x1, y1, [&](int x, int y) -> bool {
        if ((x == x0 && y == y0) || (x == x1 && y == y1)) return true;
        if (is_blocked(x, y)) { hit = Point{x, y}; return false; }
        return true;
    });
    return hit;
}

template <typename IsBlocked>
bool has_line_of_sight(int x0, int y0, int x1, int y1, IsBlocked&& is_blocked) {
    return !first_blocker(x0, y0, x1, y1, is_blocked).has_value();
}

}  // namespace bresenham
