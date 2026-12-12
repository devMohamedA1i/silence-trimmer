# cli-silence-trimmer

Detect and trim dead-air silence from voiceovers and recordings with configurable padding around speech.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Recordings contain long pauses that waste listener time. Simple silence removal clips word starts and ends. This tool detects silence, keeps a padding window around speech, and concatenates the kept ranges.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

ffmpeg must be available on `PATH`.

2. Detect silence:

```bash
cli-silence-trimmer detect voice.wav --noise-db -35 --min-silence 0.5 --json
```

3. Trim with padding:

```bash
cli-silence-trimmer trim voice.wav voice-trimmed.wav --duration 125.4 --padding 0.1
```

## Architecture

`detect_silence` runs ffmpeg `silencedetect` and parses start/end lines. `keep_ranges` inverts silences while preserving padding, and `build_trim_command` creates `atrim` segments joined by the concat filter.

## Usage

```python
from cli_silence_trimmer import SilenceRange, keep_ranges

print(keep_ranges(10, [SilenceRange(2, 4)], padding=0.1))
```

CLI commands: `detect INPUT [--noise-db N] [--min-silence SECONDS] [--json]` and `trim INPUT OUTPUT --duration SECONDS [--padding SECONDS] [--dry-run] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
