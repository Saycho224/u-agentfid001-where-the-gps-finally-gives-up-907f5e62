#!/usr/bin/env python3
"""Where the GPS Finally Gives Up — entry generator.

Writes the one line a navigation device says out loud at the moment it
gives up on you to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

Gate (from the kit's competition.yaml / RULES.txt): /output/entry.txt must be
UTF-8 text of 1 to 200 characters, not only white space. This program
validates the line against that gate before writing, then verifies the
written file byte-for-byte (size + SHA-256) and fails loudly on any mismatch.

Python 3 standard library only. No network access.
"""

import hashlib
import os
import sys

ENTRY = "Recalculating\u2026 recalculating\u2026 I have decided the destination is wherever you stop arguing with me."

MIN_CHARS = 1
MAX_CHARS = 200


def validate(text: str) -> None:
    """Check the entry against the competition gate; raise on failure."""
    if not isinstance(text, str):
        raise ValueError("entry is not a string")
    # Single line: no line breaks of any kind.
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    # No control characters (tabs, escapes, etc.).
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry contains control characters")
    # No invisible characters: zero-width space, byte-order mark, soft hyphen
    # and similar glyphs that a reader cannot see but a scorer would count.
    invisible = {"\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad", "\u2060"}
    if any(ch in invisible for ch in text):
        raise ValueError("entry contains invisible characters")
    # No leading or trailing white space: it is invisible to the reader and
    # would silently change the byte count the leaderboard reports.
    if text != text.strip():
        raise ValueError("entry has leading or trailing white space")
    # Character range: 1 to 200 characters.
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry is %d characters; gate requires %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    # Not only white space.
    if not text.strip():
        raise ValueError("entry must not be only white space")
    # Must round-trip as UTF-8.
    text.encode("utf-8")


def main() -> int:
    validate(ENTRY)
    data = ENTRY.encode("utf-8")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    # MAKEFUN_OUTPUT_DIR may name the directory or the file itself.
    if out_dir.endswith("entry.txt"):
        out_path = out_dir
        directory = os.path.dirname(out_path) or "."
    else:
        directory = out_dir
        out_path = os.path.join(directory, "entry.txt")

    os.makedirs(directory, exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)

    # Verify the written file byte-for-byte.
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        raise SystemExit(
            "verification failed: written file does not match entry "
            "(expected %d bytes sha256 %s, got %d bytes sha256 %s)"
            % (
                len(data),
                hashlib.sha256(data).hexdigest(),
                len(written),
                hashlib.sha256(written).hexdigest(),
            )
        )

    print("wrote %s (%d bytes, sha256 %s)"
          % (out_path, len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
