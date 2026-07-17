"""Validate form copy lengths and export a machine-readable submission summary."""
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"


def chinese_form_length(text: str) -> int:
    return len("".join(text.split()))


def main() -> None:
    part1 = (SUBMISSION / "part1.txt").read_text(encoding="utf-8").strip()
    part2 = (SUBMISSION / "part2.txt").read_text(encoding="utf-8").strip()
    lengths = {"part1": chinese_form_length(part1), "part2": chinese_form_length(part2)}
    if not 50 <= lengths["part1"] <= 300:
        raise ValueError(f"Part 1 length out of range: {lengths['part1']}")
    if not 300 <= lengths["part2"] <= 600:
        raise ValueError(f"Part 2 length out of range: {lengths['part2']}")
    (SUBMISSION / "submission-summary.json").write_text(
        json.dumps({"lengths": lengths, "part1": part1, "part2": part2}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(lengths, ensure_ascii=False))


if __name__ == "__main__":
    main()

