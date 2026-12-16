"""Read trusted export ZIPs and optional local votes. Write private results outside
the checkout. Only aggregate counts are printed. No network or text matching.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import zipfile
from collections import Counter, defaultdict
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path

if __package__:
    from .index import ROOT, asset_lookup, conversations
else:
    from index import ROOT, asset_lookup, conversations


def check_archive(z, expected=None):
    sizes = {i.filename: i.file_size for i in z.infolist()}
    if len(sizes) != len(z.infolist()):
        raise ValueError("Duplicate ZIP paths")
    with open(z.filename, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if expected is not None and digest != expected.lower():
        raise ValueError("Archive checksum mismatch")
    if z.testzip() is not None:
        raise ValueError("Archive CRC failure")
    manifest_count = None
    if "export_manifest.json" in sizes:
        entries = json.loads(z.read("export_manifest.json"))["export_files"]
        if any(sizes.get(x["path"]) != x["size_bytes"] for x in entries):
            raise ValueError("Missing manifest member or incorrect size")
        manifest_count = len(entries)
    return dict(sha256=digest, digest_checked=expected is not None,
                crc_pass=True, manifest_entries=manifest_count)


def first_index(z):
    """Rebuild the latest linked path set without reading message text fields."""
    files = asset_lookup(z.namelist())
    paths, chats, missing = set(), set(), []
    for chat in conversations(z):
        cid = chat.get("conversation_id") or chat["id"]
        if cid in chats:
            continue
        chats.add(cid)
        seen = set()
        for key, node in chat["mapping"].items():
            msg = node.get("message")
            if not msg:
                continue
            mid = msg.get("id") or key
            if mid in seen:
                continue
            seen.add(mid)
            if msg["author"]["role"] != "user":
                continue
            attachments = {a.get("id"): a for a in
                           (msg.get("metadata") or {}).get("attachments") or []}
            for part in (msg.get("content") or {}).get("parts") or []:
                if not isinstance(part, dict) or part.get("content_type") != "image_asset_pointer":
                    continue
                ref = (part.get("asset_pointer") or "").split("/")[-1]
                if len(files[ref]) == 1:
                    paths.add(files[ref][0])
                else:
                    missing.append((ref, attachments.get(ref, {}), cid, msg.get("create_time")))
    return paths, missing


def catalogue(z):
    if "library_files.json" not in z.namelist():
        return {}
    return {a["file_id"]: a for a in json.loads(z.read("library_files.json")) if a.get("file_id")}


def timestamp(meta):
    try:
        dt = datetime.fromisoformat(meta.get("file_upload_time") or "")
        if dt.tzinfo is not None:
            return dt
    except (ValueError, TypeError):
        pass
    return None


def hints(missing, ids, names, dimensions, times):
    """Count weak signals separately. Never turn them into resolved links."""
    counts = Counter()
    for ref, att, thread, sent in missing:
        if ref and ref in ids:
            counts["matching_id"] += 1
        if att.get("name") and att["name"].casefold() in names:
            counts["matching_name"] += 1
        if (att.get("size"), att.get("width"), att.get("height")) in dimensions:
            counts["matching_size_and_dimensions"] += 1
        if sent and thread and times.get(thread):
            gap = min(abs(sent - t) for t in times[thread])
            counts["within_hour"] += gap <= 3600
            counts["within_five_minutes"] += gap <= 300
    return dict(unresolved=len(missing), signals=counts)


def reconcile(first, rows, first_votes, second_votes):
    second = {row["sha256"] for row in rows}
    joined = {}
    for keys, votes in [(first, first_votes), (second, second_votes)]:
        for key, label in votes.items():
            if key not in keys or label not in ("Target", "Other", "Unsure"):
                raise ValueError("Unknown image or invalid vote")
            if key in joined and joined[key] != label:
                raise ValueError("Conflicting votes for the same image")
            joined[key] = label
    return dict(distinct_files=len(first | second), labels=Counter(joined.values()),
                shared_votes=len(first_votes.keys() & second_votes.keys()),
                second_pending=len(second - second_votes.keys()),
                additional_labels=Counter(v for k, v in second_votes.items() if k not in first),
                target_detection=Counter(row["detection"] for row in rows
                                         if second_votes.get(row["sha256"]) == "Target"))


def search(latest, previous=None, *, classify=None, review=False, expected=None,
           previous_expected=None, first_votes=None, second_votes=None):
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise SystemExit("Second pass requires Pillow. Install it with python3 -m pip install Pillow.") from None

    cards, rows, checks = [], [], {}
    counts, hashes = Counter(), set()
    ids, names, dimensions = set(), set(), set()
    times = defaultdict(list)
    with ExitStack() as stack:
        sources, libraries, archives = {}, {}, {}
        for tag, path, digest in (("previous", previous, previous_expected),
                                  ("latest", latest, expected)):
            if path is None:
                continue
            z = stack.enter_context(zipfile.ZipFile(path))
            archives[tag] = z
            checks[tag] = check_archive(z, digest)
            libraries[z] = catalogue(z)
            for item in z.infolist():
                if not item.is_dir():
                    sources[item.filename] = z
        latest_zip = archives["latest"]
        linked, missing = first_index(latest_zip)
        first = {hashlib.sha256(latest_zip.read(name)).hexdigest() for name in linked}
        for name in sorted(sources.keys() - linked):
            if name.lower().endswith((".json", ".html", ".txt")):
                continue
            source = sources[name]
            data = source.read(name)
            try:
                with Image.open(io.BytesIO(data)) as image:
                    image.load()
                    size = image.size
                    if review:
                        image.thumbnail((200, 200))
                        buf = io.BytesIO()
                        ImageOps.exif_transpose(image).convert("RGB").save(buf, "JPEG")
            except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
                counts["unreadable_or_non_image"] += 1
                continue
            counts["readable_paths"] += 1
            stem = Path(name).stem
            meta = libraries[source].get(stem, {})
            date = timestamp(meta)
            ids.add(stem)
            names.add(Path(name).name.casefold())
            if meta.get("file_name"):
                names.add(meta["file_name"].casefold())
            dimensions.add((len(data), *size))
            if date and meta.get("origination_thread_id"):
                times[meta["origination_thread_id"]].append(date.timestamp())
            sha = hashlib.sha256(data).hexdigest()
            if sha in hashes:
                continue
            hashes.add(sha)
            score = classify(data) if classify else None
            if score is None:
                result = "unscored"
            elif score < 0:
                result = "failed"
            else:
                result = "dog" if score >= 0.5 else "no_detection"
            repeat = sha in first
            counts["repeat" if repeat else "additional"] += 1
            counts[result] += 1
            rows.append(dict(sha256=sha, repeat=repeat, detection=result, score=score,
                             upload_month=date.strftime("%Y-%m") if date else "unknown"))
            if review:
                cards.append([sha, score, None, base64.b64encode(buf.getvalue()).decode()])
    counts["unique"] = len(rows)
    return dict(integrity=checks, first_unique=len(first), counts=counts, images=rows,
                link_checks=hints(missing, ids, names, dimensions, times),
                review=reconcile(first, rows, first_votes or {}, second_votes or {})), cards


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("latest", type=Path)
    cli.add_argument("--previous", type=Path)
    cli.add_argument("--sha256")
    cli.add_argument("--previous-sha256")
    cli.add_argument("--vision", action="store_true")
    cli.add_argument("--review", action="store_true")
    cli.add_argument("--first-votes", type=Path)
    cli.add_argument("--second-votes", type=Path)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    dest = args.out.resolve()
    if dest.is_relative_to(ROOT) or dest.exists():
        cli.error("Use a new directory outside the checkout")
    if args.previous_sha256 and not args.previous:
        cli.error("--previous-sha256 requires --previous")
    os.umask(0o077)
    classify = None
    if args.vision:
        if __package__:
            from .vision import dog
        else:
            from vision import dog
        classify = dog

    def votes(path):
        data = json.loads(path.read_text(encoding="utf8")) if path else {}
        if not isinstance(data, dict):
            cli.error("Expected a JSON object mapping hashes to votes")
        return data

    report, cards = search(args.latest, args.previous, classify=classify, review=args.review,
                           expected=args.sha256, previous_expected=args.previous_sha256,
                           first_votes=votes(args.first_votes), second_votes=votes(args.second_votes))
    dest.mkdir(parents=True)
    (dest / "second-pass.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    if args.review:
        template = (ROOT / "scripts/review.template").read_text(encoding="utf8")
        (dest / "private.html").write_text(template.replace("CARDS", json.dumps(cards)), encoding="utf8")
    print(len(report["images"]), "unique images,", report["counts"]["additional"], "additional")


if __name__ == "__main__":
    main()
