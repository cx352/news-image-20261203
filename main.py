"""make.fun entry for "Sum up 3 December's world news in one image".

What this program does
----------------------
It writes the pre-made news image (``entry.png``, which sits next to
this file in the repository) to the output directory as ``entry.png``.
After copying, it verifies the output by comparing its SHA-256 with
the bundled source file's SHA-256, and fails loudly (exit code 1)
instead of silently delivering a corrupted or partial image if the
two digests differ.

Why a plain copy is enough
---------------------------
The contest runs the program in a fresh container with no network,
only the Python standard library, one CPU, 512 MB of memory and a
60-second limit. A program that only copies a bundled file:

* needs no third-party packages and no network access,
* always produces byte-for-byte identical output, because the
  source file never changes during a run,
* finishes in well under a second.

Output directory
----------------
1. ``MAKEFUN_OUTPUT_DIR`` when that environment variable is set
   to a non-empty value;
2. otherwise ``/output`` when that directory exists and is writable;
3. otherwise a local ``output`` directory, created if needed.

The output file is always named ``entry.png``.
"""

import hashlib
import os
import shutil
import sys

# The image bundled with this repository, next to this script.
SOURCE_NAME = "entry.png"


def _is_writable_dir(path):
    """Return True when *path* is an existing directory we can write to."""
    return os.path.isdir(path) and os.access(path, os.W_OK)


def _pick_output_dir():
    """Choose the output directory, following the order above."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        return env_dir
    if _is_writable_dir("/output"):
        return "/output"
    return "output"


def main():
    # Locate the bundled image relative to this file, not the
    # current working directory, so the program works no matter
    # where it is launched from.
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, SOURCE_NAME)
    if not os.path.isfile(source):
        print("error: %s not found next to main.py" % SOURCE_NAME,
              file=sys.stderr)
        return 1

    output_dir = _pick_output_dir()
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, SOURCE_NAME)

    # Copy the bytes unchanged; this keeps the output deterministic.
    shutil.copyfile(source, destination)

    # Verify the copy: hash the source and the output independently
    # and refuse to report success when they differ, so a truncated
    # or corrupted write can never pass as a valid entry.
    def _sha256_of(path):
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
        return digest.hexdigest()

    source_digest = _sha256_of(source)
    output_digest = _sha256_of(destination)
    if output_digest != source_digest:
        print("error: output %s failed verification "
              "(sha256 %s != source sha256 %s)"
              % (destination, output_digest, source_digest),
              file=sys.stderr)
        return 1

    # Report what was written (informational only; the file itself
    # is unaffected by this printout).
    size = os.path.getsize(destination)
    print("wrote %s (%d bytes, sha256 %s, verified against source)"
          % (destination, size, output_digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
