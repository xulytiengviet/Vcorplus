package main

import (
	"bytes"
	"encoding/json"
	"strings"
	"testing"
)

func TestRulesAcrossStream(t *testing.T) {
	inputs := []passage{
		{Text: "Việt Nam đang phát triển trí tuệ nhân tạo.", Short: true},
		{Text: "VIỆT NAM đang phát triển trí tuệ nhân tạo!", Short: true},
		{Text: "Đây là địa chỉ thư điện tử của tôi, hãy liên hệ theo test@example.org."},
		{Text: "This paragraph contains nothing about language testing."},
		{Text: "Tôi yêu tiếng Việt!", Short: true},
	}
	var in, out bytes.Buffer
	for _, p := range inputs {
		if err := json.NewEncoder(&in).Encode(p); err != nil {
			t.Fatal(err)
		}
	}
	if err := run(&in, &out); err != nil {
		t.Fatal(err)
	}
	d := json.NewDecoder(&out)
	for i, why := range []string{"", "exact_duplicate", "personal_identifier", "language", ""} {
		var result decision
		if err := d.Decode(&result); err != nil {
			t.Fatal(err)
		}
		if result.Drop != why || (why == "" && result.Text != inputs[i].Text) {
			t.Fatalf("record %d: %+v", i, result)
		}
	}
	if err := run(strings.NewReader("{"), &out); err == nil {
		t.Fatal("malformed input accepted")
	}
}

func TestNearDuplicate(t *testing.T) {
	x := newIndex()
	base := "Các nhà nghiên cứu tiếng Việt đã phát triển phương pháp phân tích ngôn ngữ dựa trên nguồn văn bản phong phú và đa dạng của cộng đồng. Phương pháp này giúp kiểm tra thông tin và đánh giá kết quả một cách có hệ thống theo thời gian."
	if got := x.duplicate(base); got != "" {
		t.Fatal(got)
	}
	if got := x.duplicate(base + " Hết."); got != "near_duplicate" {
		t.Fatalf("near duplicate: %q", got)
	}
}
