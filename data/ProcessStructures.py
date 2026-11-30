#!/usr/bin/env python3
"""
Recursively wraps every .json file below the script's directory in a
lithostitched:delegating object with a height_filter spawn condition.

Run it from (or place it in) the folder containing your structure JSONs,
e.g. data/<namespace>/worldgen/structure/
"""

import json
import sys
from pathlib import Path

MIN_HEIGHT = 128
MAX_HEIGHT = 384

ROOT = Path.cwd().resolve()
SELF = Path(__file__).resolve()


def wrap(original):
    return {
        "type": "lithostitched:delegating",
        "delegate": original,
        "spawn_condition": {
            "type": "lithostitched:height_filter",
            "range_type": "absolute",
            "permitted_range": {
                "min_inclusive": MIN_HEIGHT,
                "max_inclusive": MAX_HEIGHT,
            },
        },
    }


def main():
    print(f"Current working directory: {ROOT}")
    print("All .json files in this directory and its subdirectories will be modified in place.")
    answer = input("Is this the correct directory? Type 'yes' to continue: ").strip().lower()
    if answer not in ("y", "yes"):
        print("Aborted. No files were changed.")
        return 1

    wrapped = skipped = failed = 0

    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.resolve() == SELF:
            continue
        if path.suffix.lower() != ".json":
            continue

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            print(f"[FAIL]  {path.relative_to(ROOT)}: {e}")
            failed += 1
            continue

        # Don't double-wrap if the script is run twice
        if isinstance(data, dict) and data.get("type") == "lithostitched:delegating":
            print(f"[SKIP]  {path.relative_to(ROOT)} (already wrapped)")
            skipped += 1
            continue

        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(wrap(data), f, indent=2, ensure_ascii=False)
            f.write("\n")

        print(f"[OK]    {path.relative_to(ROOT)}")
        wrapped += 1

    print(f"\nDone. Wrapped: {wrapped}, skipped: {skipped}, failed: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
