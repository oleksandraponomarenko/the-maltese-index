"""Synthetic, offline tests. No personal archives required."""
import tempfile
import unittest
import zipfile
from pathlib import Path
from examples.synthetic import make
from scripts.index import scan, compare, summary


class IndexTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / "example.zip"
        make(self.p)

    def test_fork_and_gap(self):
        result = scan(self.p)[0]
        self.assertEqual(result["inventory"]["records"], 3)
        self.assertEqual(result["images"]["unresolved"], 1)
        self.assertNotIn("dogs", result["images"])

    def test_exact_bytes(self):
        calls = []
        result = scan(self.p, classify=lambda data: calls.append(1) or .5)[0]["images"]
        self.assertEqual((len(calls), result["unique"], result["repeats"]), (1, 1, 1))
        self.assertEqual((result["candidates"], result["candidate_submissions"]), (1, 2))

    def test_change(self):
        old = self.p.with_name("old.zip")
        make(old, False)
        a, b = scan(old), scan(self.p)
        self.assertEqual(compare(a, b)["continued"], 1)
        self.assertEqual(compare(a, b)["new_records"], 2)
        self.assertEqual(compare(b, b)["new_records"], 0)

    def test_failure_is_not_a_dog(self):
        s = summary([("month", "x", True)], {"x": -1}, True)
        self.assertEqual((s["failed"], s["candidates"]), (1, 0))

    def test_unrecognized_zip(self):
        path = self.p.with_name("empty.zip")
        with zipfile.ZipFile(path, "w"):
            pass
        with self.assertRaises(ValueError):
            scan(path)

    def test_dotted_stem_does_not_shadow_shorter_id(self):
        with zipfile.ZipFile(self.p) as z:
            raw = z.read("conversations-000.json").decode()
        for i, (ref, names, expected) in enumerate([
            ("file_a.v2", ["file_a.v2.dat"], 1),
            ("file_a", ["file_a.v2.dat"], 0),
            ("file_a", ["file_a.dat", "file_a.v2.dat"], 1),
            ("file_a.v2", ["file_a.v2.png", "file_a.v2.jpg"], 0),
            ("file_a", ["file_a"], 1),
            ("file_a", ["file_a.jpg", "file_a.png"], 0),
        ]):
            with self.subTest(ref=ref, names=names):
                path = self.p.with_name(f"dots-{i}.zip")
                with zipfile.ZipFile(path, "w") as z:
                    z.writestr("conversations.json", raw.replace("file_a", ref))
                    for name in names:
                        z.writestr(name, b"synthetic")
                self.assertEqual(scan(path)[0]["images"]["resolved"], expected)
