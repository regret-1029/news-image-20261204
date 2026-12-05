#!/usr/bin/env python3
"""Copy the bundled front page (entry.png) to the grader's output folder.

The program runs offline, twice, and both runs must write identical bytes;
a plain file copy guarantees that. The output folder is $MAKEFUN_OUTPUT_DIR
outside the grader, or /output inside it.
"""
import hashlib
import os
import shutil
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(path):
    """(width, height) from a PNG file's IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    return (int.from_bytes(head[16:20], "big"),
            int.from_bytes(head[20:24], "big"))


def sha256_file(path):
    """Hex digest of a file's bytes, read in chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    nbytes = os.path.getsize(src)
    dims = png_size(src)
    if nbytes > MAX_BYTES:
        print(f"entry.png is {nbytes} bytes, over the {MAX_BYTES} cap",
              file=sys.stderr)
    if dims is None:
        print("entry.png is not a PNG file", file=sys.stderr)
    elif dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        print(f"entry.png is {dims[0]}x{dims[1]} px, "
              f"over the {MAX_SIDE}x{MAX_SIDE} cap", file=sys.stderr)
    shutil.copyfile(src, dst)
    # Confirm the copy is whole: the destination must hash exactly like
    # the source, otherwise the run's bytes are not the entry's bytes.
    if sha256_file(dst) != sha256_file(src):
        print("entry.png did not copy cleanly", file=sys.stderr)
        raise SystemExit(1)
    print(f"wrote {dst} ({nbytes} bytes, sha256 {sha256_file(src)[:12]})")


if __name__ == "__main__":
    main()
