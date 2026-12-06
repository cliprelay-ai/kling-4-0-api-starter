package main

import (
	"io"
	"net/http"
	"strings"
	"testing"
)

type mock func(*http.Request) (*http.Response, error)

func (m mock) RoundTrip(r *http.Request) (*http.Response, error) { return m(r) }

func TestVideo(t *testing.T) {
	for _, status := range []string{"completed", "failed"} {
		t.Run(status, func(t *testing.T) {
			calls := 0
			client := &http.Client{Transport: mock(func(r *http.Request) (*http.Response, error) {
				calls++
				if r.Header.Get("Authorization") != "Bearer mock" {
					t.Fatal("auth")
				}
				body := `{"task_id":"x"}`
				switch r.Method + " " + r.URL.Path {
				case "POST /v1/video/generations":
					b, _ := io.ReadAll(r.Body)
					if !strings.Contains(string(b), "kling-4.0") {
						t.Fatal("model")
					}
				case "GET /v1/tasks/x":
					body = `{"status":"` + status + `","video_url":"movie","refund_status":"refunded"}`
				default:
					t.Fatal("unexpected request")
				}
				return &http.Response{StatusCode: 200, Body: io.NopCloser(strings.NewReader(body))}, nil
			})}
			link, err := run(client, "mock", "pan")
			if calls != 2 {
				t.Fatal(calls)
			}
			if status == "completed" && (err != nil || link != "movie") {
				t.Fatal(link, err)
			}
			if status == "failed" && (err == nil || !strings.Contains(err.Error(), "refunded")) {
				t.Fatal(err)
			}
		})
	}
}
