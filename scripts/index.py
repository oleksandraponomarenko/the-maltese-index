"""Read local export ZIPs. Write private checksums, aggregates and optional review images outside this checkout. Print counts only."""
import argparse
import base64
import hashlib
import io
import json
import os
import re
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = re.compile(r'\b(?:мальтез\w*|малте[зс]\w*|еміл[іиья]\w*|эмили\w*|ем[іи]|эми|ема|эма|чубак\w*|чебак\w*|emily|maltese|chewbacca)\b',re.I)


def conversations(z):
    """Decode one object at a time from an array, including split exports."""
    parts = sorted(n for n in z.namelist()
                   if re.fullmatch(r'conversations(?:-\d+)?\.json', n))
    if not parts:
        raise ValueError("No conversation arrays found")
    decoder = json.JSONDecoder()
    for part in parts:
        with io.TextIOWrapper(z.open(part), encoding="utf-8-sig") as stream:
            buf = stream.read(1048576).lstrip()
            if not buf.startswith("["):
                raise ValueError("Expected a JSON array")
            buf = buf[1:]
            first = True
            while True:
                buf = buf.lstrip()
                if not buf:
                    buf = stream.read(1048576).lstrip()
                if buf.startswith("]"):
                    break
                if not first:
                    if not buf.startswith(","):
                        raise ValueError("Expected comma")
                    buf = buf[1:].lstrip()
                while True:
                    try:
                        item, end = decoder.raw_decode(buf)
                        break
                    except json.JSONDecodeError:
                        more = stream.read(1048576)
                        if not more:
                            raise ValueError("Incomplete conversation array") from None
                        buf = (buf + more).lstrip()
                yield item
                first, buf = False, buf[end:]


def text(content):
    pieces = [x if isinstance(x, str) else x.get("text") or ""
              for x in content.get("parts") or [] if isinstance(x, (str, dict))]
    return "\n".join(pieces) or content.get("text") or ""


def nearby(nodes, children, key):
    parent = nodes[key].get("parent")
    for _ in range(4):
        if parent not in nodes:
            break
        node = nodes[parent]
        yield text((node.get("message") or {}).get("content") or {})
        parent = node.get("parent")
    for _ in range(5):
        if len(children[key]) != 1:
            break
        key = children[key][0]
        msg = nodes[key].get("message") or {}
        content = msg.get("content") or {}
        kind = content.get("content_type")
        if msg.get("author", {}).get("role") == "user" and kind == "multimodal_text":
            break
        if kind in ("text", "multimodal_text"):
            yield text(content)


def asset_lookup(names):
    """Remove only the final extension, preserving ambiguous root stems."""
    files = defaultdict(list)
    for name in names:
        if name.startswith("file") and "/" not in name:
            files[Path(name).stem].append(name)
    return files


def scan(path, cue=DEFAULT, classify=None, review=False):
    with path.open("rb") as f:
        checksum = hashlib.file_digest(f, "sha256").hexdigest()
    counts = Counter()
    chats, keys, events, scores, thumbs = set(), {}, [], {}, {}
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(set(names)) != len(names):
            raise ValueError("Duplicate ZIP names")
        files = asset_lookup(names)
        counts.update(compressed=path.stat().st_size,
                      uncompressed=sum(i.file_size for i in z.infolist()))
        for chat in conversations(z):
            cid = chat.get("conversation_id") or chat["id"]
            if cid in chats:
                counts["duplicate_chats"] += 1
                continue
            chats.add(cid)
            nodes = chat["mapping"]
            children = defaultdict(list)
            for key, node in nodes.items():
                children[node.get("parent")].append(key)
            for key, node in nodes.items():
                msg = node.get("message")
                if not msg:
                    continue
                pair = (cid, msg.get("id") or key)
                if pair in keys:
                    counts["duplicate_records"] += 1
                    continue
                role = msg["author"]["role"]
                content = msg.get("content") or {}
                keys[pair] = hashlib.sha256(json.dumps([role, content], sort_keys=True).encode()).digest()
                body = text(content)
                counts["records"] += 1
                counts["role_" + role] += 1
                counts["characters"] += len(body)
                counts["words"] += len(re.findall(r"\w+(?:[’'-]\w+)*", body))
                if role in ("user", "assistant") and content.get("content_type") in ("text", "multimodal_text") and body.strip():
                    counts["dialogue"] += 1
                if role != "user":
                    continue
                for part in content.get("parts") or []:
                    if not isinstance(part, dict) or part.get("content_type") != "image_asset_pointer":
                        continue
                    counts["references"] += 1
                    ref = (part.get("asset_pointer") or "").split("/")[-1]
                    stamp = msg.get("create_time")
                    month = datetime.fromtimestamp(stamp, ZoneInfo("Europe/Kyiv")).strftime("%Y-%m") if stamp else "undated"
                    if len(files[ref]) != 1:
                        counts["unresolved"] += 1
                        events.append((month, None, False))
                        continue
                    raw = z.read(files[ref][0])
                    sha = hashlib.sha256(raw).hexdigest()
                    if sha not in scores:
                        scores[sha] = classify(raw) if classify else None
                        if review:
                            from PIL import Image, ImageOps
                            with Image.open(io.BytesIO(raw)) as im:
                                im.thumbnail((200, 200))
                                buf = io.BytesIO()
                                ImageOps.exif_transpose(im).convert("RGB").save(buf, "JPEG")
                                thumbs[sha] = base64.b64encode(buf.getvalue()).decode()
                    match = cue.search(body) or cue.search(" ".join(nearby(nodes, children, key)))
                    events.append((month, sha, bool(match)))
    counts["chats"] = len(chats)
    counts["estimated_tokens"] = round(counts["characters"] / 3)
    grouped = defaultdict(list)
    for event in events:
        grouped[event[0]].append(event)
    report = dict(sha256=checksum, inventory=counts, images=summary(events, scores, bool(classify)),
                  months={m: summary(grouped[m], scores, bool(classify)) for m in sorted(grouped)})
    return report, chats, keys, thumbs, scores, events


def summary(events, scores, visual):
    resolved = Counter(k for _, k, _ in events if k)
    named = {k for _, k, flag in events if k and flag}
    submissions = sum(resolved.values())
    result = dict(unique=len(resolved), resolved=submissions, repeats=submissions-len(resolved),
                  unresolved=len(events)-submissions, cue_images=len(named))
    if visual:
        dogs = {k for k in resolved if scores[k] >= 0.5}
        hits = dogs & named
        result.update(dogs=len(dogs), candidates=len(hits), candidate_submissions=sum(resolved[k] for k in hits),
                      failed=sum(scores[k] < 0 for k in resolved))
    return result


def compare(old, current):
    _, before, a, *_ = old
    _, after, b, *_ = current
    new = b.keys() - a.keys()
    return dict(new_chats=len(after-before), continued=len({cid for cid, _ in new} & before),
                missing_chats=len(before-after), new_records=len(new), missing_records=len(a.keys()-b.keys()),
                changed=sum(a[k] != b[k] for k in a.keys() & b.keys()))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--previous", type=Path)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--cue", help="Local regular expression replacing the case study markers")
    cli.add_argument("--vision", action="store_true")
    cli.add_argument("--review", action="store_true", help="Create private thumbnail HTML, needs Pillow")
    args = cli.parse_args()
    dest = args.out.resolve()
    if dest.is_relative_to(ROOT) or dest.exists():
        cli.error("Use a new directory outside the checkout")
    os.umask(0o077)
    classify = None
    if args.vision:
        from vision import dog
        classify = dog
    cue = re.compile(args.cue, re.I) if args.cue else DEFAULT
    current = scan(args.archive, cue, classify, args.review)
    report, _, _, thumbs, scores, events = current
    if args.previous:
        old = scan(args.previous, cue)
        report["previous"] = old[0]
        report["delta"] = compare(old, current)
    dest.mkdir(parents=True)
    (dest / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    if args.review:
        named = {k for _, k, flag in events if flag}
        cards = [[k, scores[k], k in named, data] for k, data in thumbs.items()]
        template = (ROOT / "scripts" / "review.template").read_text(encoding="utf8")
        (dest / "private.html").write_text(template.replace("CARDS", json.dumps(cards)), encoding="utf8")
    print(report["inventory"]["records"], "records,", len(scores), "unique resolved images")


if __name__ == "__main__":
    main()
