# SPDX-License-Identifier: AGPL-3.0-or-later
import hashlib
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

release = runpy.run_path(str(Path(__file__).with_name("release.py")))
checksum_rows = release["checksum_rows"]
ASSETS = release["ASSETS"]
notes = release["notes"]


class ReleaseTest(unittest.TestCase):
    def test_assets_and_exact_sorted_lf_checksum(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            for name in ASSETS:
                (path / name).write_bytes(name.encode())
            expected = "".join(
                f"{hashlib.sha256(name.encode()).hexdigest()}  {name}\n"
                for name in sorted(ASSETS, key=lambda val: val.encode("utf-8"))
            )
            self.assertEqual(checksum_rows(path).encode(), expected.encode())
            extra = path / "unexpected"
            extra.touch()
            with self.assertRaises(ValueError):
                checksum_rows(path)
            extra.unlink()
            target = path / "modavd_bridge.rc"
            target.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Empty"):
                checksum_rows(path)
            target.unlink()
            with self.assertRaises(ValueError):
                checksum_rows(path)

    def test_only_new_known_fragments_make_bilingual_notes(self):
        old = "changelog.d/0.change.md"
        new = "changelog.d/1.fix.md"
        def git_fixture(*args):
            if args[0] == "ls-tree":
                return (old + "\0").encode() if args[4] != "HEAD" else (
                    old + "\0" + new + "\0changelog.d/README.md\0"
                ).encode()
            self.assertEqual(args, ("show", "HEAD:" + new))
            return "修好\nFixed it\n".encode()
        with patch.dict(notes.__globals__, {"git": git_fixture}):
            rendered = notes("v0.0.1")
        self.assertEqual(rendered, "## 简体中文\n\n### 修复\n\n- 修好\n\n## English\n\n### Fixed\n\n- Fixed it\n")
        with patch.dict(notes.__globals__, {"git": lambda *a: b""}):
            self.assertEqual(notes(None), "无用户可见改动 / No user-visible changes\n")


if __name__ == "__main__":
    unittest.main()
