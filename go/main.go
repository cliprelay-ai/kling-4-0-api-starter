package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"
	"os"
	"time"
)

type job struct {
	ID     string `json:"task_id"`
	Status string `json:"status"`
	URL    string `json:"video_url"`
	Refund string `json:"refund_status"`
}

func run(client *http.Client, key, prompt string) (string, error) {
	call := func(method, path string, data []byte) (job, error) {
		var result job
		req, err := http.NewRequest(method, "https://cliprelayai.com/v1/"+path, bytes.NewReader(data))
		if err != nil {
			return result, err
		}
		req.Header.Set("Authorization", "Bearer "+key)
		req.Header.Set("Content-Type", "application/json")
		resp, err := client.Do(req)
		if err != nil {
			return result, err
		}
		defer resp.Body.Close()
		if resp.StatusCode/100 != 2 {
			return result, fmt.Errorf("%s HTTP %d", method, resp.StatusCode)
		}
		err = json.NewDecoder(resp.Body).Decode(&result)
		return result, err
	}

	data, err := json.Marshal(map[string]any{"model": "kling-4.0", "resolution": "720p", "duration": 5, "prompt": prompt})
	if err != nil {
		return "", err
	}
	created, err := call("POST", "video/generations", data)
	if err != nil {
		return "", err
	}
	if created.ID == "" {
		return "", fmt.Errorf("missing task ID")
	}
	fmt.Fprintln(os.Stderr, "Task", created.ID)
	for i := 0; i < 120; i++ {
		j, err := call("GET", "tasks/"+url.PathEscape(created.ID), nil)
		if err != nil {
			return "", err
		}
		switch j.Status {
		case "completed":
			if j.URL == "" {
				return "", fmt.Errorf("missing video URL")
			}
			return j.URL, nil
		case "failed":
			return "", fmt.Errorf("generation failed, refund %s", j.Refund)
		}
		time.Sleep(10 * time.Second)
	}
	return "", fmt.Errorf("poll limit reached, resume using the task ID")
}

func main() {
	key := os.Getenv("CLIPRELAY_API_KEY")
	if key == "" || len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "Set CLIPRELAY_API_KEY and pass one quoted prompt")
		os.Exit(1)
	}
	client := &http.Client{Timeout: 120 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	link, err := run(client, key, os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println(link)
}
