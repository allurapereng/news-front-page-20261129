"""Entrypoint for the news-image-20261129 entry: ship the held front page.

The front page itself was drawn during development by a Pillow program
(kept in this repository as draw.py), which rendered entry.png from
stories.json. The grading machine, however, runs this program with a
standard-library-only Python 3.13 — nothing is installed there, not even
Pillow — so the drawing program cannot run at grading time.

The competition rules expressly allow the simpler shape used here: "the
simplest entry is a repository holding the image and a one-line program
that copies it there". So this entrypoint holds the finished image next
to itself and copies it, byte for byte, into the output directory.

Because the source file never changes, both grading runs write exactly
the same bytes: the copy is deterministic by construction.
"""

import os
import shutil
import sys

IMAGE_NAME = "entry.png"


def output_directory():
    """Where the grader wants the image: MAKEFUN_OUTPUT_DIR if the
    harness set one, else /output when that directory exists, else the
    current directory."""
    from_env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if from_env:
        return from_env
    if os.path.isdir("/output"):
        return "/output"
    return "."


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    if not os.path.isfile(source):
        print(f"error: {IMAGE_NAME} not found next to main.py", file=sys.stderr)
        return 1
    target_dir = output_directory()
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, IMAGE_NAME)
    shutil.copyfile(source, target)
    print(f"wrote {target} ({os.path.getsize(target)} bytes, copied from {source})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
