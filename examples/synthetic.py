"""Generate two tiny fictional exports outside the checkout. No private input."""
import base64
import json
import sys
import zipfile
from pathlib import Path

PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


def make(path, extended=True):
    nodes = {"root": {"message": None, "parent": None}}
    for i, ref in enumerate(["file_a", "file_b", "file_missing"] if extended else ["file_a"]):
        content = {"content_type": "multimodal_text", "parts": [
            "Emily" if not i else "Another frame",
            {"content_type": "image_asset_pointer", "asset_pointer": "sediment://" + ref}]}
        nodes[str(i)] = {"parent": "0" if i else "root", "message": {
            "id": str(i), "create_time": 1773000000 + i, "author": {"role": "user"}, "content": content}}
    with zipfile.ZipFile(path, "x") as z:
        z.writestr("conversations-000.json", json.dumps([{"conversation_id": "demo", "mapping": nodes}]))
        z.writestr("conversations-001.json", "[]")
        z.writestr("file_a.dat", PIXEL)
        if extended:
            z.writestr("file_b.dat", PIXEL)


if __name__ == "__main__":
    dest = Path(sys.argv[1]).resolve()
    if dest.is_relative_to(Path(__file__).resolve().parents[1]):
        raise SystemExit("Choose an external directory")
    dest.mkdir(parents=True, exist_ok=False)
    make(dest / "before.zip", False)
    make(dest / "after.zip")
