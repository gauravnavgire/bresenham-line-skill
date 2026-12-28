// Test driver for tests/vectors.json (see tools/check_all.py). Reads commands on stdin.
// Build: g++ -std=c++17 -O2 -Wall -Wextra cli.cpp -o cli
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include "bresenham.hpp"

int main() {
    std::string raw;
    while (std::getline(std::cin, raw)) {
        std::istringstream in(raw);
        std::string cmd;
        if (!(in >> cmd)) continue;
        std::vector<int> a;
        for (int v; in >> v;) a.push_back(v);
        if (cmd == "line") {
            bool first = true;
            for (const auto& p : bresenham::line(a[0], a[1], a[2], a[3])) {
                std::cout << (first ? "" : " ") << p.x << ',' << p.y;
                first = false;
            }
            std::cout << '\n';
        } else if (cmd == "los") {
            std::set<std::pair<int, int>> walls;
            for (int i = 0; i < a[4]; ++i) walls.insert({a[5 + 2 * i], a[6 + 2 * i]});
            auto hit = bresenham::first_blocker(a[0], a[1], a[2], a[3],
                                                [&](int x, int y) { return walls.count({x, y}) > 0; });
            if (hit) std::cout << "blocked " << hit->x << ',' << hit->y << '\n';
            else std::cout << "visible\n";
        }
    }
}
