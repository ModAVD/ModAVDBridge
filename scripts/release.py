# SPDX-License-Identifier: AGPL-3.0-or-later
"""Prepare the files for an already validated component release."""

import argparse
import hashlib
from pathlib import Path
import re
import subprocess

VERSION_RE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+", re.ASCII)
KINDS = {
    "feat": ("新增", "Added"),
    "fix": ("修复", "Fixed"),
    "change": ("变更", "Changed"),
    "remove": ("移除", "Removed"),
}
ASSETS = frozenset({
    "libmodavd_bridge.so", "libmodavd_gate.so", "modavd_bridge.rc",
    "modavd-prefetch", "next-libmodavd_bridge.so", "libmodavd_gate_next.so",
})


def git(*args):
    return subprocess.check_output(["git", *args])


def fragment_paths(ref):
    return set(filter(None, git("ls-tree", "-r", "--name-only", "-z", ref, "--",
                                "changelog.d/").decode("utf-8").split("\0")))


def notes(previous):
    initial = fragment_paths(previous) if previous else set()
    groups = {kind: [] for kind in KINDS}
    for path in sorted(fragment_paths("HEAD") - initial, key=lambda val: val.encode("utf-8")):
        ext = path.split(".")
        if len(ext) < 3 or ext[-1] != "md" or ext[-2] not in groups:
            continue
        lines = git("show", f"HEAD:{path}").decode("utf-8").splitlines()
        if len(lines) != 2 or not all(line.strip() for line in lines):
            raise ValueError(f"Expected two nonempty bilingual lines in {path}.")
        groups[ext[-2]].append(lines)
    if not any(groups.values()):
        return "无用户可见改动 / No user-visible changes\n"
    sections = []
    for language, title in enumerate(("简体中文", "English")):
        sections.append(f"## {title}")
        for kind, labels in KINDS.items():
            if groups[kind]:
                entries = "\n".join(f"- {entry[language]}" for entry in groups[kind])
                sections.append(f"### {labels[language]}\n\n{entries}")
    return "\n\n".join(sections) + "\n"


def checksum_rows(directory):
    files = {path.name: path for path in directory.iterdir()}
    if files.keys() != ASSETS or any(not p.is_file() or p.is_symlink() for p in files.values()):
        raise ValueError("Artifacts do not match the six required regular release files.")
    result = []
    for name in sorted(files, key=lambda val: val.encode("utf-8")):
        if files[name].stat().st_size == 0:
            raise ValueError(f"Empty release file: {name}")
        with files[name].open("rb") as fp:
            result.append(f"{hashlib.file_digest(fp, 'sha256').hexdigest()}  {name}\n")
    return "".join(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", default="")
    parser.add_argument("--assets", type=Path)
    parser.add_argument("--notes", type=Path)
    args = parser.parse_args()
    if (args.assets is None) != (args.notes is None):
        parser.error("--assets and --notes must be supplied together")
    try:
        previous = args.previous
        if previous and (not previous.startswith("v") or not VERSION_RE.fullmatch(previous[1:])):
            raise ValueError("--previous must be empty or a numeric vX.Y.Z tag")
        if args.assets is not None:
            rows = checksum_rows(args.assets)
            release_notes = notes(previous)
            args.notes.write_bytes(release_notes.encode("utf-8"))
            (args.assets / "SHA256SUMS.txt").write_bytes(rows.encode("ascii"))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"release: {error}\n")


if __name__ == "__main__":
    main()
