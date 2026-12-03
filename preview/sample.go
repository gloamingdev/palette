// Go preview for gloaming.
package main

import (
	"errors"
	"fmt"
)

const Limit = 3

type Shape interface {
	Area() float64
}

type Circle struct {
	Radius float64
}

type Kind int

const (
	KindCircle Kind = iota
	KindSquare
)

func (c *Circle) Area() float64 {
	return 3.14159 * c.Radius * c.Radius
}

func Map[T, U any](items []T, f func(T) U) []U {
	out := make([]U, 0, len(items))
	for _, item := range items {
		out = append(out, f(item))
	}
	return out
}

func fetch(id int, ch chan<- string) {
	if id > 10 {
		ch <- ""
		return
	}
	ch <- "hello"
}

func main() {
	shapes := []Shape{&Circle{Radius: 2}}
	areas := Map(shapes, func(s Shape) float64 { return s.Area() })
	ch := make(chan string)
	go fetch(1, ch)
	err := errors.New("boom")
	fmt.Printf("%v %d %s %v %v\n", areas, Limit, <-ch, err, KindSquare)
}
