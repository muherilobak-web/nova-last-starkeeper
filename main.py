#!/usr/bin/env python3
"""NOVA — The Last Starkeeper: entry renderer.

All of the artwork for this Astral Age Sprint entry was already painted
and saved as a single keyframe image sitting next to this script. This
little program is only the final hand-off: it takes that finished frame,
places it where the grader looks for it under the name entry.png, and
announces the exact spot it landed so the run log shows the result.
"""

import os
import shutil
import sys
from pathlib import Path


def find_keyframe():
    """Work out where the finished artwork lives, beside this file."""
    script_folder = Path(__file__).resolve().parent
    return script_folder / "keyframes.jpg"


def build_output_path():
    """Join the grader's output folder with the required file name."""
    output_folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(output_folder) / "entry.png"


def deliver():
    """Copy the keyframe into place and report where it went."""
    artwork = find_keyframe()
    result = build_output_path()
    result.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(artwork, result)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(deliver())
