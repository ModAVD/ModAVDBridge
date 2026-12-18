# SPDX-License-Identifier: AGPL-3.0-or-later
import hashlib
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

release = runpy.run_path(str(Path(__file__).with_name("release.py")))
previous_tag = release["previous_tag"]
checksum_rows = release["checksum_rows"]
ASSETS = release["ASSETS"]
notes = release["notes"]
validate = release["validate"]


class ReleaseTest(unittest.TestCase):
    def test_numeric_tag_order_and_ignored_tags(self):
        tags = ["upstream-99.0.0", "v4.0.0-rc", "v0.9.9", "v0.12.0"]
        self.assertEqual(previous_tag(tags, "1.0.0"), "v0.12.0")
        self.assertIsNone(previous_tag(tags[:2], "1.0.0"))
        for rejected in ("0.12.0", "0.11.99", "v1.0.0", "1.0.0-beta", "１.0.0"):
            with self.subTest(rejected=rejected), self.assertRaises(ValueError):
                previous_tag(tags, rejected)

    def test_validate_rejects_wrong_dispatch_checkout_or_version(self):
        head = "0" * 40
        git_outputs = [(head + "\n").encode(), b"1.0.0\n", b"v0.9.3\n"]
        with patch.dict(validate.__globals__, {"git": lambda *a: git_outputs.pop(0)}):
            self.assertEqual(validate("1.0.0", "refs/heads/main", head), "v0.9.3")
        with self.assertRaisesRegex(ValueError, "main branch"):
            validate("1.0.0", "refs/tags/v1.0.0", head)
        with patch.dict(validate.__globals__, {"git": lambda *a: b"another\n"}):
            with self.assertRaisesRegex(ValueError, "dispatched commit"):
                validate("1.0.0", "refs/heads/main", head)
        git_outputs = [(head + "\n").encode(), b"1.0.1\n"]
        with patch.dict(validate.__globals__, {"git": lambda *a: git_outputs.pop(0)}):
            with self.assertRaisesRegex(ValueError, "VERSION"):
                validate("1.0.0", "refs/heads/main", head)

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
