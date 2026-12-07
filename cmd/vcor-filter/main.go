// Command vcor-filter applies Gạo's Vietnamese and privacy filters to JSON lines.
// The session owns the duplicate index for all sources and splits in a build.
package main

import (
	"bufio"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"strings"

	"github.com/tamnd/gao/cover"
	"github.com/tamnd/gao/mill"
	"github.com/tamnd/gao/sift"
	"golang.org/x/text/unicode/norm"
)

type passage struct {
	Text  string `json:"text"`
	Short bool   `json:"short"`
}

type decision struct {
	Drop string `json:"drop,omitempty"`
	Text string `json:"text,omitempty"`
}

type index struct {
	exact map[[32]byte]bool
	bands map[uint64][]int
	sigs  []mill.Signature
}

func newIndex() *index {
	return &index{exact: make(map[[32]byte]bool), bands: make(map[uint64][]int)}
}

func (x *index) duplicate(text string) string {
	key := sha256.Sum256([]byte(mill.Key(text)))
	if x.exact[key] {
		return "exact_duplicate"
	}
	signature := mill.Sign(text)
	bands := mill.Default().Hashes(signature)
	for _, band := range bands {
		for _, i := range x.bands[band] {
			if signature.Similarity(x.sigs[i]) >= 0.85 {
				return "near_duplicate"
			}
		}
	}
	x.exact[key] = true
	i := len(x.sigs)
	x.sigs = append(x.sigs, signature)
	for _, band := range bands {
		x.bands[band] = append(x.bands[band], i)
	}
	return ""
}

func (x *index) filter(p passage) decision {
	text := norm.NFC.String(strings.Join(strings.Fields(p.Text), " "))
	lang := sift.Identify(text)
	if !lang.Vietnamese() && !(p.Short && lang.Tokens >= 3 && lang.Rate() >= 0.8 && lang.Marked >= 2) {
		return decision{Drop: "language"}
	}
	for _, span := range cover.Find(text) {
		if cover.L2.Covers(span.Kind) {
			return decision{Drop: "personal_identifier"}
		}
	}
	if reason := x.duplicate(text); reason != "" {
		return decision{Drop: reason}
	}
	return decision{Text: text}
}

func run(in io.Reader, out io.Writer) error {
	reader := json.NewDecoder(in)
	encoder := json.NewEncoder(out)
	index := newIndex()
	for {
		var p passage
		if err := reader.Decode(&p); err != nil {
			if err == io.EOF {
				return nil
			}
			return err
		}
		if err := encoder.Encode(index.filter(p)); err != nil {
			return err
		}
	}
}

func main() {
	if err := run(bufio.NewReader(os.Stdin), os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
