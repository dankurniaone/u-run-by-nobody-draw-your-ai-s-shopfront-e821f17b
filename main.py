#!/usr/bin/env python3
"""Deliver the FRESH TAKES shopfront picture.

The picture itself is drawn by draw_shopfront.py (build time) and shipped
as entry.png next to this file. This runner only copies it to wherever
the grader expects output. Standard library only.
"""
import os
import shutil
import sys


def find_entry():
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (os.path.join(here, "entry.png"),
                      os.path.join(os.getcwd(), "entry.png"),
                      "entry.png"):
        if os.path.isfile(candidate):
            return candidate
    return None


PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def looks_like_png(path):
    try:
        with open(path, "rb") as handle:
            return handle.read(len(PNG_MAGIC)) == PNG_MAGIC
    except OSError:
        return False


def output_dirs():
    """Candidate output dirs, de-duplicated, env override first."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    candidates.extend(["/output", os.path.join(os.getcwd(), "output")])
    seen, unique = set(), []
    for directory in candidates:
        key = os.path.realpath(directory)
        if key not in seen:
            seen.add(key)
            unique.append(directory)
    return unique


def main():
    source = find_entry()
    if source is None:
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    if not looks_like_png(source):
        print(f"{source} is not a PNG; refusing to deliver it", file=sys.stderr)
        return 1

    written = []
    for directory in output_dirs():
        try:
            os.makedirs(directory, exist_ok=True)
            dest = os.path.join(directory, "entry.png")
            if os.path.realpath(dest) == os.path.realpath(source):
                written.append(dest)  # already in place; copying would truncate
                continue
            shutil.copyfile(source, dest)
            written.append(dest)
        except OSError as exc:
            print(f"skip {directory}: {exc}", file=sys.stderr)

    if not written:
        print("no output directory was writable", file=sys.stderr)
        return 1
    for dest in written:
        print(f"wrote {dest} ({os.path.getsize(dest)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
