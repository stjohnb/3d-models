#!/usr/bin/env python3
"""Write a content manifest of the site so the main deploy uploads only changes.

``aws s3 sync`` compares size and modification time, and a fresh build gives
every file a new time, so an unaided sync re-uploads the whole site. This
script hashes every file and writes one sorted ``<sha256>  <relative path>``
line each. Files whose path and hash are in the previous deploy's manifest get
an old modification time, which makes the sync skip them.

A missing or unreadable previous manifest marks nothing, so everything uploads.
See docs/ci-pipeline.md, "18. Deploy to S3".

Usage: deploy_manifest.py SITE_DIR OUTPUT [--previous MANIFEST]
"""

import argparse
import hashlib
import os
import pathlib
import sys

# 2000-01-01T00:00:00Z: older than any object in the bucket.
UNCHANGED_MTIME = 946684800


def hash_site(site):
    """Return {relative POSIX path: sha256} for every file under site."""
    hashes = {}
    for path in pathlib.Path(site).rglob("*"):
        if path.is_file():
            with path.open("rb") as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            hashes[path.relative_to(site).as_posix()] = digest
    return hashes


def read_manifest(path):
    """Return {relative path: sha256}, or {} when there is no usable manifest."""
    if path is None:
        return {}
    try:
        lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return {}
    entries = {}
    for line in lines:
        digest, separator, name = line.partition("  ")
        if separator:
            entries[name] = digest
    return entries


def write_manifest(hashes, path):
    lines = [f"{digest}  {name}\n" for name, digest in hashes.items()]
    pathlib.Path(path).write_text("".join(sorted(lines)), encoding="utf-8")


def mark_unchanged(site, hashes, previous):
    """Backdate files that match the previous manifest; return how many."""
    unchanged = [name for name, digest in hashes.items() if previous.get(name) == digest]
    for name in unchanged:
        os.utime(pathlib.Path(site) / name, (UNCHANGED_MTIME, UNCHANGED_MTIME))
    return len(unchanged)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("site", help="site directory about to be synced")
    parser.add_argument("output", help="where to write the new manifest (outside the site)")
    parser.add_argument("--previous", help="manifest of the last completed deploy")
    args = parser.parse_args(argv)

    hashes = hash_site(args.site)
    unchanged = mark_unchanged(args.site, hashes, read_manifest(args.previous))
    write_manifest(hashes, args.output)
    print(
        f"Deploy manifest: {len(hashes)} files, {unchanged} unchanged, "
        f"{len(hashes) - unchanged} to upload"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
