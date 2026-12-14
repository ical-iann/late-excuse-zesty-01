#!/usr/bin/env python3
"""Write one single-sentence late excuse to /output/entry.txt.

The entry is a fixed, deterministic line: a concrete toddler mishap
that explains the delay, landing on a spoken pun as the twist.
Only the Python standard library is used.
"""

import os
from pathlib import Path

# One sentence, well inside the 1-160 character gate. "Literally"
# is the spoken tag that lets the cold-feet pun land without
# explaining it.
LINE = (
    "Sorry I'm late \u2014 my toddler hid one of my shoes in the fridge, "
    "so I showed up with cold feet, literally."
)

MIN_CHARS = 1
MAX_CHARS = 160


def validate(line: str) -> str:
    """Enforce the entry gate before anything is written."""
    if not line or not line.strip():
        raise ValueError("entry must not be empty")
    if line != line.strip():
        raise ValueError("entry must not have surrounding whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(line)}"
        )
    # A single sentence: exactly one terminal punctuation mark,
    # and it must be the final character.
    terminators = [ch for ch in line if ch in ".!?"]
    if len(terminators) != 1 or line[-1] not in ".!?":
        raise ValueError("entry must be exactly one sentence")
    # Must be encodable as UTF-8, as the gate requires.
    line.encode("utf-8")
    return line


def main() -> None:
    line = validate(LINE)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    # Atomic write: write a temp file in the same directory, flush
    # it to disk, then os.replace it over the target so a reader
    # never sees a partial entry.
    tmp = out_dir / ".entry.txt.tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, target)


if __name__ == "__main__":
    main()
