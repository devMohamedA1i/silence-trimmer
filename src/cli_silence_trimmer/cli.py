"""CLI for cli-silence-trimmer."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from . import __version__
from .core import build_trim_command, detect_silence, keep_ranges


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-silence-trimmer",
        description="Detect and trim dead-air silence from voice recordings.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    d = sub.add_parser("detect", help="list silence ranges")
    d.add_argument("input", type=Path)
    d.add_argument("--noise-db", type=float, default=-35)
    d.add_argument("--min-silence", type=float, default=0.5)
    d.add_argument("--json", action="store_true")
    t = sub.add_parser("trim", help="trim silence and concatenate kept audio")
    t.add_argument("input", type=Path)
    t.add_argument("output", type=Path)
    t.add_argument("--noise-db", type=float, default=-35)
    t.add_argument("--min-silence", type=float, default=0.5)
    t.add_argument("--duration", type=float, required=True, help="media duration in seconds")
    t.add_argument("--padding", type=float, default=0.1)
    t.add_argument("--dry-run", action="store_true")
    t.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "detect":
            ranges = detect_silence(args.input, args.noise_db, args.min_silence)
            if args.json:
                print(json.dumps([r.to_dict() for r in ranges], indent=2))
            else:
                for r in ranges:
                    print(f"{r.start:.3f} -> {r.end:.3f} ({r.duration:.3f}s)")
            return 0
        ranges = keep_ranges(
            args.duration,
            detect_silence(args.input, args.noise_db, args.min_silence),
            padding=args.padding,
        )
        command = build_trim_command(args.input, args.output, ranges)
        if args.dry_run:
            print(
                json.dumps({"ranges": ranges, "command": command})
                if args.json
                else " ".join(command)
            )
            return 0
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise RuntimeError(result.stderr or "ffmpeg trim failed")
        print(f"wrote {args.output}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
