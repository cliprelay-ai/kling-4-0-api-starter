# Kling 4.0, Wan 3.0 and Nano Banana Pro API starter

## Price comparison

USD per second of video or per generated image, as of 2026-12-06. The reference column uses the official rates listed in [ClipRelay's public catalog](https://cliprelayai.com/pricing). Vendor quotes have not been independently verified.

| Model | Resolution | Unit | ClipRelay retail | Official reference | Example at retail |
|---|---|---|---:|---:|---:|
| Kling 4.0 | 720p | second | $0.1256 | $0.157 | $0.628 / 5 s |
| Kling 4.0 | 1080p | second | $0.188 | $0.235 | $0.940 / 5 s |
| Wan 3.0 | 480p | second | $0.023 | $0.050 | $0.115 / 5 s |
| Wan 3.0 | 720p | second | $0.052 | $0.100 | $0.260 / 5 s |
| Wan 3.0 | 1080p | second | $0.110 | $0.200 | $0.550 / 5 s |
| Nano Banana Pro | 1K | image | $0.026 | $0.134 | $0.026 / image |
| Nano Banana Pro | 2K | image | $0.030 | $0.134 | $0.030 / image |
| Nano Banana Pro | 4K | image | $0.034 | $0.240 | $0.034 / image |

Use Kling to animate between two specific frames, Wan at 480p to try several prompts cheaply, or Nano Banana Pro to make stills. Compare both video models at 720p for the same duration.

## 30-second quickstart

In Bash, enter a [ClipRelay API key](https://cliprelayai.com/relay) at the hidden prompt. The last command submits **one paid** five-second clip and downloads it when ready. Rendering can take minutes.

```bash
git clone https://github.com/cliprelay-ai/kling-4-0-api-starter.git
cd kling-4-0-api-starter
read -rsp 'API key: ' CLIPRELAY_API_KEY && echo
export CLIPRELAY_API_KEY
python3 python/starter.py video "A slow crane shot over a harbor at dawn" harbor.mp4
```

### More examples

Run only the command you need. Each submission is billable. No third-party packages are required. Keep task IDs for recovery and treat signed output URLs as private.

**Python 3.9+** · Set FIRST_URL and LAST_URL to publicly reachable HTTPS images in the intended order. Choose a fresh filename. For stills, select 1K, 2K or 4K. The download preserves the original bytes.

```bash
python3 python/starter.py video "Move from the pier to the boat" boat.mp4 --resolution 1080p --frames "$FIRST_URL" "$LAST_URL"
python3 python/starter.py image "Watercolor harbor at dawn" harbor.img --tier 2K
```

**Node.js 24.2+ (TypeScript ESM)** · Two prompts submit two 480p clips for $0.23 total. IDs go to stderr as each submission succeeds. Polling starts after submission and prints signed URLs to stdout. GET delays double from 2 to 30 seconds and respect longer Retry-After intervals. If submission stops partway through, resume the printed IDs individually.

```bash
node node/wan.mts "Pan across the harbor" "Follow a boat into the harbor"
```

**Go 1.18+** · Submit one Kling clip, poll and print the signed URL.

```bash
go run go/main.go "A boat passing under a bridge"
```

**Bash and cURL 7.76+** · Choose `kling`, `wan` or `image`. Video returns a `task_id`. Set TASK_ID to that value and repeat the poll command until completed or failed. Images return `data[0].url` directly.

```bash
bash curl/start.sh wan
bash curl/start.sh poll "$TASK_ID"
```

To resume and download any video without submitting again, use the same account.

```bash
python3 python/starter.py resume "$TASK_ID" recovered.mp4
```

### Offline tests

Run from the repository root. No key, network access or generation credits are required.

```bash
python3 -m unittest discover -s python
node --test node/wan.test.mts
go vet go/main.go go/main_test.go
go test -v go/main.go go/main_test.go
bash curl/test.sh
```

## Common errors and 100% automatic refunds

| Signal | What to do |
|---|---|
| 400 / invalid request | Check the model ID, tier, prompt and frame URLs. Inspect the error before resubmitting. |
| 401 | Verify the Bearer key is active and exported in the current shell. |
| 403 / insufficient_quota | Check account access, wallet balance and the key's spending limit. |
| 404 on a task | Verify the ID and use the account that submitted it. |
| 429 | Reduce submission volume. Honor Retry-After when polling. |
| 5xx or timeout | Retry GET with backoff. A timed-out POST may have created a paid job. Check request history before submitting again. |
| 200 with status failed | Read refund_status. HTTP success only means the status lookup succeeded. |

A confirmed asynchronous video failure triggers a **100% automatic refund** of the generation charge to your ClipRelay balance. `refunded` confirms the credit. `pending_review` means the credit is unconfirmed. Check billing history and contact support with the task ID if it remains unresolved. Never include your key.

A polling timeout, interrupted download or expired link does not establish generation failure. Poll the existing ID again and use the latest `video_url` without forwarding your Bearer key.

## Direct links

- [Kling 4.0](https://cliprelayai.com/models/kling-4.0)
- [Wan 3.0](https://cliprelayai.com/models/wan-3.0)
- [Nano Banana Pro](https://cliprelayai.com/models/nano-banana-pro)
- [Price calculator](https://cliprelayai.com/calculator)
- [Service status](https://cliprelayai.com/status)

## Related ClipRelay Repositories

[ClipRelay AI](https://cliprelayai.com) · [GitHub organization](https://github.com/cliprelay-ai)

[Remote MCP](https://github.com/cliprelay-ai/cliprelay-ai-mcp) · [Brand knowledge base](https://github.com/cliprelay-ai/brand-knowledge-base) · [Seedance 2.5](https://github.com/cliprelay-ai/seedance-2-5-api-starter) · [Claude Code](https://github.com/cliprelay-ai/claude-code-gateway-setup) · [ComfyUI](https://github.com/cliprelay-ai/cliprelay-comfyui-nodes) · [n8n](https://github.com/cliprelay-ai/n8n-ai-video-workflows)
