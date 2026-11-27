#!/usr/bin/env python3
"""Entry point for the news-image-20261126 bounty (b245, numbers variant).

Standard library only: the grader runs this in a sandbox with no
third-party packages installed, so it imports nothing beyond os and
shutil. It copies the pre-rendered front page (entry.png, built by
gen.py at build time) straight into the output directory.

The copy uses shutil.copyfile directly onto the destination path, so
the output file keeps a normal readable mode (0644): no temporary
file, no rename, no mode surprises for the grader. It also checks the
rendered image is really there before copying, so a missing build
fails loudly instead of writing nothing.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        raise SystemExit(f"missing rendered image: {src}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # Pin a world-readable mode whatever the caller's umask is, so the
    # grader (a different user) can always read the output.
    os.chmod(dst, 0o644)
    return dst


if __name__ == "__main__":
    print(main())
