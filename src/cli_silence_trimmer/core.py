"""Detect silence gaps and build trim filters with padding."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass

SILENCE_START = re.compile(r"silence_start:\s*([0-9.]+)")
SILENCE_END = re.compile(r"silence_end:\s*([0-9.]+)")


@dataclass(frozen=True, slots=True)
class SilenceRange:
    start: float
    end: float

    @property
    def duration(self):
        return self.end - self.start

    def to_dict(self):
        return {"start": self.start, "end": self.end, "duration": self.duration}


def parse_silencedetect(text):
    starts = [float(x) for x in SILENCE_START.findall(text or "")]
    ends = [float(x) for x in SILENCE_END.findall(text or "")]
    ranges = []
    for start, end in zip(starts, ends, strict=False):
        if end > start:
            ranges.append(SilenceRange(start, end))
    return ranges


def build_detect_command(input_path, noise_db=-35, min_silence=0.5):
    return [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(input_path),
        "-vn",
        "-af",
        "silencedetect=noise=" + f"{noise_db}dB:d={min_silence}",
        "-f",
        "null",
        "-",
    ]


def keep_ranges(duration, silences, padding=0.1, min_gap=0.15):
    kept = []
    cursor = 0.0
    for silence in sorted(silences, key=lambda s: s.start):
        trim_start = max(cursor, silence.start + padding)
        trim_end = min(duration, silence.end - padding)
        if trim_start > cursor:
            kept.append((cursor, trim_start))
        if trim_end > trim_start and trim_end - trim_start >= min_gap:
            cursor = trim_end
        else:
            cursor = max(cursor, min(duration, silence.end - padding))
    if cursor < duration:
        kept.append((cursor, duration))
    merged = []
    for start, end in kept:
        if end <= start:
            continue
        if merged and start <= merged[-1][1] + 1e-9:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def build_trim_command(input_path, output_path, ranges):
    if not ranges:
        raise ValueError("at least one kept range is required")
    filters = []
    labels = []
    for index, (start, end) in enumerate(ranges):
        filters.append(f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS[a{index}]")
        labels.append(f"[a{index}]")
    filters.append("".join(labels) + f"concat=n={len(ranges)}:v=0:a=1[out]")
    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(input_path),
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[out]",
    ]
    command.append(str(output_path))
    return command


def detect_silence(input_path, noise_db=-35, min_silence=0.5, runner=subprocess.run):
    result = runner(
        build_detect_command(input_path, noise_db, min_silence),
        capture_output=True,
        text=True,
        check=False,
    )
    return parse_silencedetect(result.stderr or result.stdout or "")
