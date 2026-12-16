#!/usr/bin/env python3
"""Decode the bundled base64 JPEG (image.b64) and write it to entry.png.

Output path resolution, in order:
  1. MAKEFUN_OUTPUT_DIR env var (entry.png inside it)
  2. OUTPUT_PATH env var (used verbatim as the file path)
  3. argv[2] directory argument (entry.png inside it)
  4. /output/entry.png
"""

import base64
import os
import sys

JPEG_MAGIC = b"\xff\xd8"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "image.b64")
    try:
        with open(src, "r", encoding="ascii") as f:
            data = f.read().strip()
    except OSError as e:
        print(f"error: cannot read {src}: {e}", file=sys.stderr)
        return 1

    try:
        raw = base64.b64decode(data, validate=True)
    except Exception as e:
        print(f"error: image.b64 is not valid base64: {e}", file=sys.stderr)
        return 1

    if not raw or not raw.startswith(JPEG_MAGIC):
        print("error: decoded image.b64 is empty or is not a JPEG "
              "(expected FF D8 magic bytes at the start)", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    out_path_env = os.environ.get("OUTPUT_PATH", "").strip()
    argv_dir = sys.argv[2].strip() if len(sys.argv) > 2 else ""
    if out_dir:
        out_path = os.path.join(out_dir, "entry.png")
    elif out_path_env:
        out_path = out_path_env
    elif argv_dir:
        out_path = os.path.join(argv_dir, "entry.png")
    else:
        out_path = "/output/entry.png"

    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    try:
        with open(out_path, "wb") as f:
            f.write(raw)
    except OSError as e:
        print(f"error: cannot write {out_path}: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
