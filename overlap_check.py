#!/usr/bin/env python3
"""Report overlaps in one short UTF-8 SRT without writing files. MIT."""
import argparse
from pathlib import Path
import re
import sys

STAMP = re.compile(r"([0-9]{2}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})")
LIMIT = 1024 * 1024

def milliseconds(text):
    match = STAMP.fullmatch(text.strip())
    if not match:
        raise ValueError("expected HH:MM:SS,mmm")
    h, m, s, ms = map(int, match.groups())
    return ((60 * h + m) * 60 + s) * 1000 + ms

def times(source):
    text = source.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text or "\x00" in text or "\ufffd" in text:
        raise ValueError("empty input or invalid characters")
    previous_start = -1
    for index, block in enumerate(re.split(r"\n(?:[ \t]*\n)+", text), 1):
        lines = block.split("\n")
        if len(lines) < 3 or not re.fullmatch(r"[0-9]+", lines[0].strip()):
            raise ValueError(f"block {index} needs a number, a time range and text")
        if lines[1].count("-->") != 1 or any("-->" in s for s in lines[2:]):
            raise ValueError(f"check time arrows and blank lines near block {index}")
        try:
            start, stop = map(milliseconds, lines[1].split("-->"))
        except ValueError as exc:
            raise ValueError(f"block {index}: {exc}") from exc
        if stop <= start or start < previous_start:
            raise ValueError(f"invalid duration or order at block {index}")
        previous_start = start
        yield index, start, stop

def overlaps(text):
    """Return one witness for each cue that starts before an earlier cue ends."""
    seen = []
    furthest_end = -1
    witness = None
    for index, start, stop in times(text):
        if start < furthest_end:
            seen.append((witness, index, min(stop, furthest_end) - start))
        if stop > furthest_end:
            furthest_end = stop
            witness = index
    return seen

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("srt", type=Path, help="a single local SRT, up to 1 MiB")
    args = parser.parse_args()
    try:
        if not args.srt.is_file():
            raise ValueError("choose a regular file")
        with args.srt.open("rb") as fp:
            data = fp.read(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError("file exceeds 1 MiB")
        findings = overlaps(data.decode("utf-8-sig"))
    except (ValueError, OSError) as exc:
        print(f"Cannot check: {exc}", file=sys.stderr)
        return 2
    for earlier, later, length in findings:
        print(f"Blocks {earlier} and {later} overlap by {length} ms.")
    if not findings:
        print("No overlaps found.")
    return int(bool(findings))

if __name__ == "__main__":
    sys.exit(main())
