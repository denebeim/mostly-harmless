"""Offline test of real gitlink semantics with synthetic local repositories."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from check_private_checkout import check, CheckoutError


def git(p, *args):
    return subprocess.run(["git", "-C", str(p), *args], check=True, capture_output=True, text=True).stdout.strip()


class PrivateCheckoutTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.parent = self.base / "parent"
        self.private = self.base / "private"
        for p in (self.parent, self.private):
            p.mkdir()
            git(p, "init", "-q")
            git(p, "config", "user.name", "Fixture")
            git(p, "config", "user.email", "fixture@example.invalid")
        (self.private / "site.txt").write_text("synthetic\n")
        git(self.private, "add", "site.txt")
        git(self.private, "commit", "-qm", "fixture")
        git(self.parent, "-c", "protocol.file.allow=always", "submodule", "add", str(self.private), "pii")
        git(self.parent, "commit", "-qm", "pin")

    def test_matching(self):
        check(self.parent)

    def test_dirty(self):
        (self.parent / "pii" / "site.txt").write_text("dirty\n")
        with self.assertRaises(CheckoutError):
            check(self.parent)

    def test_uninitialized(self):
        git(self.parent, "submodule", "deinit", "-f", "pii")
        with self.assertRaises(CheckoutError):
            check(self.parent)

    def test_wrong_revision(self):
        git(self.private, "commit", "--allow-empty", "-qm", "new")
        git(self.parent / "pii", "fetch", "origin")
        git(self.parent / "pii", "checkout", git(self.private, "rev-parse", "HEAD"))
        with self.assertRaises(CheckoutError):
            check(self.parent)

    def test_staged_mapping_change(self):
        with (self.parent / ".gitmodules").open("a") as f:
            f.write("# changed\n")
        git(self.parent, "add", ".gitmodules")
        with self.assertRaises(CheckoutError):
            check(self.parent)


if __name__ == "__main__":
    unittest.main()
