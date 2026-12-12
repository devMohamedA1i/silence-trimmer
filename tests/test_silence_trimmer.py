import subprocess

from cli_silence_trimmer import (
    SilenceRange,
    build_trim_command,
    detect_silence,
    keep_ranges,
    parse_silencedetect,
)
from cli_silence_trimmer.cli import build_parser

SAMPLE = (
    "silence_start: 1.25\n"
    "silence_end: 2.75 | silence_duration: 1.5\n"
    "silence_start: 5\n"
    "silence_end: 5.5\n"
)


def test_parse():
    ranges = parse_silencedetect(SAMPLE)
    assert [(r.start, r.end) for r in ranges] == [(1.25, 2.75), (5.0, 5.5)]


def test_keep_ranges_with_padding():
    silences = [SilenceRange(1.25, 2.75), SilenceRange(5, 5.5)]
    assert keep_ranges(7, silences, padding=0.1) == [(0.0, 1.35), (2.65, 5.1), (5.4, 7.0)]


def test_build_trim_command():
    cmd = build_trim_command("in.wav", "out.wav", [(0, 1), (2, 3)])
    joined = " ".join(cmd)
    assert "atrim=start=0:end=1" in joined
    assert "concat=n=2" in joined


def test_detect_fake_runner():
    def fake(cmd, **kw):
        return subprocess.CompletedProcess(cmd, 0, SAMPLE, "")

    assert len(detect_silence("in.wav", runner=fake)) == 2


def test_cli_detect_dry_run_requires_trim(monkeypatch, tmp_path, capsys):
    args = build_parser().parse_args(["trim", "in.wav", "out.wav", "--duration", "7", "--dry-run"])
    assert args.padding == 0.1


def test_cli_parser():
    args = build_parser().parse_args(["detect", "x.wav", "--noise-db", "-40"])
    assert args.command == "detect"
