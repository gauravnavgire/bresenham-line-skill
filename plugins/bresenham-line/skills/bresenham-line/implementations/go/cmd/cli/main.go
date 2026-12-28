// Command cli is the test driver for tests/vectors.json (see tools/check_all.py).
package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"

	"example.com/bresenham"
)

func main() {
	sc := bufio.NewScanner(os.Stdin)
	for sc.Scan() {
		t := strings.Fields(sc.Text())
		if len(t) == 0 {
			continue
		}
		a := make([]int, len(t)-1)
		for i, v := range t[1:] {
			a[i], _ = strconv.Atoi(v)
		}
		switch t[0] {
		case "line":
			parts := []string{}
			for _, p := range bresenham.Line(a[0], a[1], a[2], a[3]) {
				parts = append(parts, fmt.Sprintf("%d,%d", p.X, p.Y))
			}
			fmt.Println(strings.Join(parts, " "))
		case "los":
			walls := map[bresenham.Point]bool{}
			for i := 0; i < a[4]; i++ {
				walls[bresenham.Point{X: a[5+2*i], Y: a[6+2*i]}] = true
			}
			if hit, ok := bresenham.FirstBlocker(a[0], a[1], a[2], a[3], func(x, y int) bool {
				return walls[bresenham.Point{X: x, Y: y}]
			}); ok {
				fmt.Printf("blocked %d,%d\n", hit.X, hit.Y)
			} else {
				fmt.Println("visible")
			}
		}
	}
}
