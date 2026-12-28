// The same work as speed.bx, with go-jmespath and the one of JMESPath Community.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"time"

	community "github.com/jmespath-community/go-jmespath"
	"github.com/jmespath/go-jmespath"
)

func us(what, who string, times int, work func() error) {
	best := 1e18
	for r := 0; r < 5; r++ {
		start := time.Now()
		for i := 0; i < times; i++ {
			if err := work(); err != nil {
				panic(err)
			}
		}
		if took := float64(time.Since(start).Nanoseconds()) / 1000 / float64(times); took < best {
			best = took
		}
	}
	fmt.Printf("%s~%s~%f\n", what, who, best)
}

func main() {
	dir := os.Args[1]
	texts := map[string][]byte{}
	values := map[string]any{}
	for _, name := range []string{"small", "large"} {
		text, err := os.ReadFile(dir + "/" + name + ".json")
		if err != nil {
			panic(err)
		}
		var value any
		if err := json.Unmarshal(text, &value); err != nil {
			panic(err)
		}
		texts[name], values[name] = text, value
	}
	questions, err := os.ReadFile(dir + "/questions.txt")
	if err != nil {
		panic(err)
	}
	for _, line := range strings.Split(strings.TrimSpace(string(questions)), "\n") {
		name, question, _ := strings.Cut(line, "|")
		times := 20
		if name == "small" {
			times = 5000
		}
		document := func() any { return values[name] }
		if strings.Contains(question, "sort_by") {
			// Both sort the document itself: each search gets a list of its own, or all
			// after the first would sort what is sorted already.
			whole := values[name].(map[string]any)
			document = func() any { return map[string]any{"orders": append([]any{}, whole["orders"].([]any)...)} }
		}
		a := jmespath.MustCompile(question)
		us(name+": "+question, "Go", times, func() error { _, err := a.Search(document()); return err })
		b := community.MustCompile(question)
		us(name+": "+question, "Go, community", times, func() error { _, err := b.Search(document()); return err })
	}

	long := "sort_by(orders[?paid && total > `50` && city != 'Laval'], &total)[-5:].{id: id, total: total, first: lines[0].item}"
	for _, one := range []string{"shop.address.city", long} {
		times := 2000
		if one == long {
			times = 500
		}
		us("read: "+one, "Go", times, func() error { _, err := jmespath.Compile(one); return err })
		us("read: "+one, "Go, community", times, func() error { _, err := community.Compile(one); return err })
	}
	question := "orders[?city == 'Laval'].total"
	a := jmespath.MustCompile(question)
	us("from text to text: "+question, "Go", 5, func() error {
		var value any
		if err := json.Unmarshal(texts["large"], &value); err != nil {
			return err
		}
		found, err := a.Search(value)
		if err != nil {
			return err
		}
		_, err = json.Marshal(found)
		return err
	})
}
