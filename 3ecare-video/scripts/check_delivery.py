"""Read-only checks for a local, constant-frame-rate, two-mix MP4 delivery."""
import argparse
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def run(args):
    return subprocess.check_output(args, text=True, encoding="utf-8")


def stream_digest(file, stream):
    return run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(file),
                "-map", "0:" + stream + ":0", "-c", "copy", "-f", "hash",
                "-hash", "sha256", "-"]).strip()


def inspect(path, args, original):
    file = path.resolve(strict=True)
    data = json.loads(run(["ffprobe", "-v", "error", "-show_streams",
                           "-of", "json", str(file)]))
    def single(kind):
        found = [s for s in data["streams"] if s["codec_type"] == kind]
        require(len(found) == 1, f"{path}: expected one {kind} stream")
        return found[0]
    v, a = single("video"), single("audio")
    fps = Fraction(v["avg_frame_rate"])
    require(fps > 0 and Fraction(v["r_frame_rate"]) == fps, f"{path}: check frame rate")
    frames = int(v["nb_frames"])
    length = frames / float(fps)
    size = f"{v['width']}x{v['height']}"
    print(f"{file.name}: {size}, {frames} frames @ {fps}, {length:.4f}s")
    for actual, expected in [(size, args.size), (fps, args.fps), (frames, args.frames)]:
        require(expected is None or actual == expected, f"{path}: expected {expected}, got {actual}")
    require(abs(float(v["duration"]) - length) < .002, f"{path}: inconsistent video duration")
    require(abs(float(a["duration"]) - length) < 1 / float(fps), f"{path}: audio length mismatch")
    require(abs(float(v["start_time"]) - float(a["start_time"])) < 1 / float(fps),
            f"{path}: start times differ by a frame or more")
    run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(file),
         "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])
    audio = stream_digest(file, "a")
    if original:
        require(audio == stream_digest(original.resolve(strict=True), "a"),
                f"{path}: audio is not a stream copy of {original}")
        print("  Audio stream matches original.")
    return (size, fps, frames, float(v["start_time"]), stream_digest(file, "v")), audio, length


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("vo", type=Path)
    p.add_argument("novo", type=Path)
    p.add_argument("--size", help="e.g. 1920x1080")
    p.add_argument("--frames", type=int)
    p.add_argument("--fps", type=Fraction)
    p.add_argument("--originals", nargs=2, type=Path, metavar=("VO", "NOVO"),
                   help="Only when both audio streams should have been copied unchanged")
    p.add_argument("--cues", type=Path, help="JSON list of [label, start_seconds, end_seconds]")
    args = p.parse_args()
    first, second = args.originals or (None, None)
    v1, a1, limit = inspect(args.vo, args, first)
    v2, a2, _ = inspect(args.novo, args, second)
    require(v1 == v2, "Picture streams differ. This check expects the same video stream.")
    require(a1 != a2, "Identical audio streams. Check the selected mixes.")
    print("Matching video streams, distinct audio streams. Both files decode.")
    if args.cues:
        rows = json.loads(args.cues.read_text(encoding="utf-8-sig"))
        require(isinstance(rows, list) and rows, "Expected a nonempty cue list")
        prev = None
        for name, start, end in rows:
            require(math.isfinite(start) and math.isfinite(end) and 0 <= start < end <= limit,
                    f"Invalid cue {name}")
            if prev is not None:
                require(start >= prev, f"Overlapping or out-of-order narration at {name}")
                print(f"Gap before {name}: {start-prev:.3f}s")
            prev = end


if __name__ == "__main__":
    try:
        main()
    except (OSError, TypeError, ValueError, KeyError, ZeroDivisionError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Check failed: {exc}")
