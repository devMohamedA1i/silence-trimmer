"""Silence detection and trimming helpers."""

from .core import (
    SilenceRange,
    build_detect_command,
    build_trim_command,
    detect_silence,
    keep_ranges,
    parse_silencedetect,
)

__version__ = "0.1.0"
__all__ = [
    "SilenceRange",
    "build_detect_command",
    "build_trim_command",
    "detect_silence",
    "keep_ranges",
    "parse_silencedetect",
]
