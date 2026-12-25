"""CLI utility that validates and writes the 2026 one-line life review entry."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys

DEFAULT_OUTPUT_PATH = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 200


@dataclass(frozen=True)
class EntrySpec:
    """Immutable specification and validation rules for the competition entry."""

    text: str
    min_chars: int = MIN_CHARS
    max_chars: int = MAX_CHARS

    def validate(self) -> int:
        """Validate entry constraints and return the character count."""
        if not self.text or not self.text.strip():
            raise ValueError("Entry text must not be empty or whitespace only.")
        if "\n" in self.text or "\r" in self.text:
            raise ValueError("Entry text must be a single line with no line breaks.")
        char_count = len(self.text)
        if char_count < self.min_chars or char_count > self.max_chars:
            raise ValueError(
                f"Entry length ({char_count}) must be between "
                f"{self.min_chars} and {self.max_chars} characters."
            )
        # Confirm clean UTF-8 encoding round-trip.
        encoded = self.text.encode("utf-8")
        if encoded.decode("utf-8") != self.text:
            raise ValueError("Entry text failed UTF-8 round-trip validation.")
        # Guard against accidental multi-sentence punctuation.
        if self.text.count(".") != 1 or not self.text.endswith("."):
            raise ValueError("Entry text must be one sentence ending with a single period.")
        return char_count


ENTRY = EntrySpec(
    text=(
        "Ambitious 2026 biopic: I bought 19 spice jars to cook at home and "
        "ordered takeout 61 times; the driver has my gate code memorized, no sequel."
    )
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse optional CLI flags while keeping /output/entry.txt as the default target."""
    parser = argparse.ArgumentParser(
        description="Validate and write the Funniest One-Line Review of 2026 entry."
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Destination file path (default: /output/entry.txt).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print the entry without writing to disk.",
    )
    return parser.parse_args(argv)


def publish_entry(spec: EntrySpec, output_path: Path, dry_run: bool = False) -> int:
    """Validate the entry and write it as UTF-8 bytes without a trailing newline."""
    char_count = spec.validate()
    if dry_run:
        print(spec.text)
        return char_count

    payload = spec.text.encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(payload)
    return char_count


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        char_count = publish_entry(ENTRY, args.output, dry_run=args.dry_run)
    except ValueError as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        # Handle read-only or unavailable /output paths gracefully during local checks.
        print(f"Write failed for {args.output}: {exc}", file=sys.stderr)
        print(ENTRY.text)
        return 1

    if not args.dry_run:
        print(f"Wrote {char_count} characters (UTF-8) to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
