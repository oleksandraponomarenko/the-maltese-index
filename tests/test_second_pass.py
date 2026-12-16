"""Synthetic ZIPs only. No model, network or personal files."""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from examples.synthetic import PIXEL, make
from scripts.second_pass import search

try:
    from PIL import Image
except ImportError:
    Image = None


@unittest.skipUnless(Image, "Pillow is required for the second pass")
class SecondPassTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.latest = Path(tmp.name) / "now.zip"
        self.old = self.latest.with_name("old.zip")
        make(self.latest)
        make(self.old, False)
        buf = io.BytesIO()
        Image.new("RGB", (3, 2), "blue").save(buf, "PNG")
        self.blue = buf.getvalue()
        self.first = hashlib.sha256(PIXEL).hexdigest()
        self.extra = hashlib.sha256(self.blue).hexdigest()

    def test_union_first_path_wins_and_latest_bytes_win(self):
        with zipfile.ZipFile(self.old, "a") as z:
            z.writestr("file_x.dat", PIXEL)
            z.writestr("file_a.alt.dat", self.blue)
            z.writestr("library_files.json", json.dumps([
                dict(file_id="file_a.alt", file_upload_time="2024-03-12T08:00:00Z")]))
        with zipfile.ZipFile(self.latest, "a") as z:
            z.writestr("file_x.dat", self.blue)
            z.writestr("nested/copy.png", PIXEL)
            z.writestr("notes.TXT", PIXEL)
            z.writestr("broken.dat", b"not an image")
        calls = []
        result, cards = search(self.latest, self.old, review=True,
                               classify=lambda raw: calls.append(raw) or (.5 if raw == PIXEL else -1))
        self.assertEqual(calls, [self.blue, PIXEL])
        self.assertEqual(len(cards), 2)
        self.assertEqual(result["counts"], dict(readable_paths=3, unique=2, repeat=1,
                         additional=1, dog=1, failed=1, unreadable_or_non_image=1))
        self.assertEqual([r["upload_month"] for r in result["images"]], ["2024-03", "unknown"])
        self.assertEqual(result["review"]["distinct_files"], 2)

    def test_empty_search(self):
        report, cards = search(self.latest)
        self.assertFalse(cards)
        self.assertEqual(report["counts"]["unique"], 0)
        self.assertEqual(report["first_unique"], 1)

    def test_integrity(self):
        good = hashlib.sha256(self.latest.read_bytes()).hexdigest()
        self.assertTrue(search(self.latest, expected=good)[0]["integrity"]["latest"]["digest_checked"])
        with self.assertRaisesRegex(ValueError, "checksum"):
            search(self.latest, self.old, previous_expected="0"*64)
        with zipfile.ZipFile(self.old, "a") as z:
            z.writestr("export_manifest.json", json.dumps(dict(export_files=[
                dict(path="file_a.dat", size_bytes=0)])))
        with self.assertRaisesRegex(ValueError, "manifest"):
            search(self.latest, self.old)

    def test_crc(self):
        raw = self.latest.read_bytes()
        self.latest.write_bytes(raw.replace(PIXEL, b"X"+PIXEL[1:], 1))
        with self.assertRaisesRegex(ValueError, "Archive CRC failure"):
            search(self.latest)

    def test_weak_signals_do_not_resolve(self):
        path = self.latest.with_name("metadata.zip")
        with zipfile.ZipFile(self.latest) as source, zipfile.ZipFile(path, "w") as z:
            chats = json.loads(source.read("conversations-000.json"))
            msg = chats[0]["mapping"]["2"]["message"]
            msg["metadata"] = dict(attachments=[dict(id="file_missing", name="test.png",
                                    size=len(self.blue), width=3, height=2)])
            z.writestr("conversations.json", json.dumps(chats))
            z.writestr("file_a.dat", PIXEL)
            z.writestr("file_b.dat", PIXEL)
            z.writestr("file_x.dat", self.blue)
            z.writestr("library_files.json", json.dumps([dict(file_id="file_x",
                file_upload_time="2026-03-08T20:00:00Z", file_name="test.png",
                origination_thread_id="demo")]))
        result, _ = search(path)
        self.assertEqual(result["link_checks"]["unresolved"], 1)
        signals = result["link_checks"]["signals"]
        self.assertEqual(signals["matching_name"], 1)
        self.assertEqual(signals["matching_size_and_dimensions"], 1)
        self.assertEqual(signals["within_five_minutes"], 1)
        self.assertEqual(result["counts"]["unscored"], 1)

    def test_vote_join(self):
        with zipfile.ZipFile(self.latest, "a") as z:
            z.writestr("copy.dat", PIXEL)
            z.writestr("more.dat", self.blue)
        result, _ = search(self.latest, first_votes={self.first: "Target"},
                           second_votes={self.first: "Target", self.extra: "Unsure"},
                           classify=lambda raw: .49)
        review = result["review"]
        self.assertEqual(review["labels"], {"Target": 1, "Unsure": 1})
        self.assertEqual(review["shared_votes"], 1)
        self.assertEqual(review["target_detection"], {"no_detection": 1})
        self.assertEqual(review["second_pending"], 0)
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            search(self.latest, first_votes={self.first: "Target"}, second_votes={self.first: "Other"})
        with self.assertRaisesRegex(ValueError, "Unknown"):
            search(self.latest, second_votes={"unknown": "Target"})
