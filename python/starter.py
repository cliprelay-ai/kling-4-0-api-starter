import argparse
import json
import os
import shutil
import sys
import time
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE = "https://cliprelayai.com/v1/"


def api(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(BASE + path, data, {"Content-Type": "application/json"})
    req.add_unredirected_header("Authorization", "Bearer " + os.environ["CLIPRELAY_API_KEY"])
    with urlopen(req, timeout=300) as response:
        return json.load(response)


def kling(prompt, resolution="720p", frames=None):
    body = dict(model="kling-4.0", prompt=prompt, duration=5,
                resolution=resolution, aspect_ratio="16:9")
    if frames is not None:
        first, last = frames
        if not all(url.startswith("https://") for url in (first, last)):
            raise ValueError("Both frame URLs must use HTTPS")
        body.update(mode="frames", first_frame_url=first, last_frame_url=last)
    return api("video/generations", body)["task_id"]


def poll(task):
    print("Task", task, file=sys.stderr)
    for _ in range(120):
        job = api("tasks/" + quote(task, safe=""))
        if job["status"] == "completed":
            return job["video_url"]
        if job["status"] == "failed":
            raise RuntimeError("Generation failed. Refund " + job.get("refund_status", "unknown"))
        time.sleep(10)
    raise TimeoutError("Resume polling with the same task ID")


def image(prompt, tier):
    body = dict(model="nano-banana-pro", prompt=prompt, resolution=tier, size="1:1", n=1)
    return api("images/generations", body)["data"][0]["url"]


def download(url, path):
    if not url.startswith("https://"):
        raise ValueError("Expected a signed HTTPS URL")
    with urlopen(url, timeout=120) as source, open(path, "xb") as target:
        shutil.copyfileobj(source, target)


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    video = commands.add_parser("video")
    video.add_argument("prompt")
    video.add_argument("--frames", nargs=2, metavar=("FIRST", "LAST"))
    video.add_argument("--resolution", choices=["720p", "1080p"], default="720p")
    still = commands.add_parser("image")
    still.add_argument("prompt")
    still.add_argument("--tier", choices=["1K", "2K", "4K"], default="1K")
    resume = commands.add_parser("resume")
    resume.add_argument("task")
    for cmd in (video, still, resume):
        cmd.add_argument("output")
    args = parser.parse_args()
    if os.path.exists(args.output):
        parser.error("Choose a new output filename")
    if args.command == "image":
        url = image(args.prompt, args.tier)
    else:
        task = args.task if args.command == "resume" else kling(args.prompt, args.resolution, args.frames)
        url = poll(task)
    download(url, args.output)


if __name__ == "__main__":
    main()
