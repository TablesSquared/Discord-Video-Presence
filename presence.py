import argparse
import os
import time
from pathlib import Path

import cv2

# [cheesecake] defaults
CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID", "1549416655522627644")
IMAGE_BASE = "https://raw.githubusercontent.com/TablesSquared/Discord-Video-Presence/main/frames"
ROOT = Path(__file__).resolve().parent
VIDEOS, FRAMES, ASCII = ROOT / "videos", ROOT / "frames", ROOT / "ascii"


def list_frames(name):
    folder = FRAMES / name
    frames = sorted(folder.glob("frame_*.png"))
    if not frames:
        raise SystemExit(f"No frames in {folder}. Run: python presence.py slice <video>")
    return frames


def to_ascii(path, width, height, threshold, dark, light):
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    image = cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)
    return "\n".join("".join(dark if px < threshold else light for px in row) for row in image)


def slice_video(args):
    from tqdm import tqdm

    video = VIDEOS / args.video
    out = FRAMES / video.stem
    out.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        cap.release()
        raise SystemExit(f"Could not read {video}")

    # [cheesecake] evenly spaced frames, centre-cropped to a square
    picks = [round(i * (total - 1) / (args.count - 1)) for i in range(args.count)]
    compression = round((100 - args.quality) / 100 * 9)
    for i, pos in enumerate(tqdm(picks, desc="Extracting")):
        cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
        ok, frame = cap.read()
        if not ok:
            print(f"Skipped frame {pos}")
            continue
        h, w = frame.shape[:2]
        side = min(w, h)
        x, y = (w - side) // 2, (h - side) // 2
        frame = cv2.resize(frame[y:y + side, x:x + side], (args.size, args.size))
        cv2.imwrite(str(out / f"frame_{i:03d}.png"), frame, [cv2.IMWRITE_PNG_COMPRESSION, compression])
    cap.release()
    print(f"Saved {args.count} frames to {out}")


def export_ascii(args):
    out = ASCII / args.name
    out.mkdir(parents=True, exist_ok=True)
    for path in list_frames(args.name):
        text = to_ascii(path, args.width, args.height, args.threshold, args.dark, args.light)
        (out / f"{path.stem}.txt").write_text(text, encoding="utf-8")
    print(f"Wrote ASCII frames to {out}")


def play(args):
    from pypresence import Presence

    frames = list_frames(args.name)
    base = f"{args.image_base.rstrip('/')}/{args.name}"
    rpc = Presence(args.client_id)
    rpc.connect()
    start = time.time()
    i = 0
    print(f"Playing {len(frames)} frames at {args.fps} fps. Ctrl+C to stop.")
    try:
        while True:
            path = frames[i]
            # [cheesecake] hover text shows the ASCII frame in ascii mode, else a frame counter
            hover = (to_ascii(path, args.width, args.height, args.threshold, args.dark, args.light)
                     if args.ascii else f"Frame {i + 1}/{len(frames)}")
            try:
                rpc.update(details=args.details, state=args.state, start=start,
                           large_image=f"{base}/{path.name}", large_text=hover)
            except Exception as e:
                print(f"Update failed: {e}")
            i = (i + 1) % len(frames)
            time.sleep(1 / args.fps)
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        rpc.close()


def ascii_options(p):
    p.add_argument("--width", type=int, default=20)
    p.add_argument("--height", type=int, default=6)
    p.add_argument("--threshold", type=int, default=128, help="0-255, pixels below this are dark")
    p.add_argument("--dark", default="░")
    p.add_argument("--light", default="█")


def main():
    parser = argparse.ArgumentParser(description="Play a video as your Discord Rich Presence.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("slice", help="cut a video in videos/ into square PNG frames")
    p.add_argument("video", help="file name inside videos/, e.g. badapple2.mp4")
    p.add_argument("--count", type=int, default=150)
    p.add_argument("--size", type=int, default=512, help="output side length in px")
    p.add_argument("--quality", type=int, default=90, help="0-100, maps to PNG compression")
    p.set_defaults(run=slice_video)

    p = sub.add_parser("ascii", help="export frames as ASCII text files")
    p.add_argument("name", help="frame folder inside frames/")
    ascii_options(p)
    p.set_defaults(run=export_ascii)

    p = sub.add_parser("play", help="loop frames on your Discord status")
    p.add_argument("name", help="frame folder inside frames/")
    p.add_argument("--fps", type=float, default=0.5, help="Discord throttles fast updates; keep it low")
    p.add_argument("--details", default="Bad Apple!!")
    p.add_argument("--state", default="Now playing")
    p.add_argument("--ascii", action="store_true", help="show the ASCII frame as hover text")
    p.add_argument("--client-id", default=CLIENT_ID, help="Discord app ID (or set DISCORD_CLIENT_ID)")
    p.add_argument("--image-base", default=IMAGE_BASE, help="public URL that holds frames/<name>/")
    ascii_options(p)
    p.set_defaults(run=play)

    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
