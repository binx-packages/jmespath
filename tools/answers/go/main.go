// Answers the questions of make.py: a line with [document, question], a line with JSON or `!`.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"strings"

	community "github.com/jmespath-community/go-jmespath"
	"github.com/jmespath/go-jmespath"
)

func ask(which, question string, document any) (answer string) {
	defer func() {
		if recover() != nil {
			answer = "!"
		}
	}()
	var found any
	var err error
	if which == "community" {
		found, err = community.Search(question, document)
	} else {
		found, err = jmespath.Search(question, document)
	}
	if err != nil {
		return "!"
	}
	var text strings.Builder
	encoder := json.NewEncoder(&text)
	encoder.SetEscapeHTML(false)
	if encoder.Encode(found) != nil {
		return "!"
	}
	return strings.TrimSpace(text.String())
}

func main() {
	lines := bufio.NewScanner(os.Stdin)
	lines.Buffer(nil, 1<<24)
	for lines.Scan() {
		var pair [2]any
		if err := json.Unmarshal(lines.Bytes(), &pair); err != nil {
			panic(err)
		}
		fmt.Println(ask(os.Args[1], pair[1].(string), pair[0]))
	}
}
