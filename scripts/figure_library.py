#!/usr/bin/env python3
"""Read-only local figure-reference discovery. Never treats references as study data."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "references/adapters/local-figure-library.json"
CARDS = ROOT / "references/figure-exemplars.json"
INTENTS = ROOT / "references/figure-search-intents.json"
LEGACY_TIERS = {"重点参考", "拓展参考", "备查原图"}
TIERS = {"focus": {"重点参考"}, "extension": {"拓展参考"}, "selected": {"重点参考", "拓展参考"}, "archive": {"备查原图"}, "curated": LEGACY_TIERS, "history": LEGACY_TIERS, "all": LEGACY_TIERS}
CATEGORIES = {f"{i:02d}" for i in range(1, 11)} | {"90"}
BOUNDARY = "Style references only. Search/byte verification is not visual inspection, scientific evidence, citation verification or editability."

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def inside(root, relative):
    if not isinstance(relative, str) or not relative.strip() or Path(relative).is_absolute():
        raise ValueError("Library path must be relative")
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Library path escapes configured root: " + relative)
    return path

def load(root=None):
    config = read(CONFIG)
    library = Path(root or os.environ.get(config["root_environment_variable"]) or config["default_root"]).expanduser().resolve()
    index_path = inside(library, config["index_relative_path"])
    if not index_path.is_file():
        raise ValueError(f"Library index unavailable: {index_path}; use --root or {config['root_environment_variable']}")
    data = read(index_path)
    if not isinstance(data, list):
        raise ValueError("Library index must be a list")
    seen = set()
    for row in data:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            raise ValueError("Invalid library record")
        if row["id"].casefold() in seen:
            raise ValueError("Duplicate canonical figure ID: " + row["id"])
        seen.add(row["id"].casefold())
        inside(library, row.get("library_path"))
        if row.get("tier") not in TIERS["all"] or row.get("category_code") not in CATEGORIES:
            raise ValueError("Unknown tier/category for " + row["id"])
        if (row["category_code"] == "90") != (row["tier"] == "备查原图"):
            raise ValueError("Archive tier/category mismatch for " + row["id"])
        if not isinstance(row.get("sha256"), str) or not re.fullmatch(r"[a-fA-F0-9]{64}", row["sha256"]):
            raise ValueError("Invalid image digest for " + row["id"])
        human = row.get("human_curation")
        if "human_curation" in row:
            if not isinstance(human, dict) or human.get("status") not in {"selected", "rejected", "maybe", "not_in_review_snapshot"}:
                raise ValueError("Invalid human curation for " + row["id"])
            if human.get("status") == "selected" and human.get("authority") != "user_manual_review":
                raise ValueError("Missing manual selection authority for " + row["id"])
        for key in ("preview_path", "thumbnail"):
            if row.get(key):
                inside(library, row[key])
    return library, index_path, data

def cards():
    return {row["id"]: row for row in read(CARDS)["cards"]} if CARDS.is_file() else {}

def human_selected(row):
    human = row.get("human_curation") or {}
    return human.get("status") == "selected" and human.get("authority") == "user_manual_review"

def eligible(row, tier, human_policy):
    """Curation is an overlay: preserve legacy tiers and exact path-level decisions."""
    if tier == "curated":
        return human_selected(row)
    if tier == "history":
        return row.get("source") == "nature" and not human_selected(row)
    if tier in {"all", "archive"}:
        return row["tier"] in TIERS[tier]
    if human_policy and row.get("source") == "nature":
        # A selected alias wins for identical bytes; rejected/maybe/unreviewed
        # content cannot return through a legacy machine-picked recommendation.
        return human_selected(row) and (tier == "selected" or row["tier"] in TIERS[tier])
    return row["tier"] in TIERS[tier]

def intent_catalog():
    return read(INTENTS)["intents"]

def ranked_matches(data, query="", category=None, tier="selected", source=None, intent=None):
    if tier not in TIERS:
        raise ValueError("Unknown tier")
    if category is not None:
        category = str(category).zfill(2)
        if category not in CATEGORIES:
            raise ValueError("category must be 01..10 or 90 (archive)")
    notes = cards()
    profile = None
    if intent:
        profile = intent_catalog().get(intent)
        if profile is None:
            raise ValueError("Unknown data intent; use the intents command")
    human_policy = any("human_curation" in row for row in data if row.get("source") == "nature")
    tokens = query.casefold().split()
    matches = []
    for row in data:
        if not eligible(row, tier, human_policy) or (category and row["category_code"] != category) or (source and row.get("source") != source):
            continue
        # Only use an observation card when its exact original image still matches.
        card = notes.get(row["id"], {})
        if card.get("sha256") != row["sha256"]:
            card = {}
        primary = json.dumps([row["id"], row.get("title"), card], ensure_ascii=False).casefold()
        other = json.dumps([row.get(k) for k in ("category", "learn", "use_for", "metadata", "aliases", "human_curation")], ensure_ascii=False).casefold()
        intent_score = 0
        if profile:
            terms = [term.casefold() for term in profile["terms"]]
            card_text = json.dumps(card, ensure_ascii=False).casefold()
            if any(term in card_text for term in terms):
                intent_score = 8
            elif any(term in primary or term in other for term in terms):
                intent_score = 2
            elif row["category_code"] not in profile["categories"]:
                continue
        if not all(token in primary or token in other for token in tokens):
            continue
        score = intent_score + sum(4 if token in primary else 1 for token in tokens)
        matches.append((score, row))
    matches.sort(key=lambda pair: (not human_selected(pair[1]), -pair[0], pair[1]["tier"] != "重点参考", pair[1].get("priority") != "先看40", pair[1]["id"]))
    return [row for _, row in matches]

def search(data, query="", category=None, tier="selected", source=None, limit=5, intent=None, offset=0):
    if limit < 1 or limit > 50:
        raise ValueError("limit must be 1..50")
    if offset < 0:
        raise ValueError("offset must be nonnegative")
    matches = ranked_matches(data, query, category, tier, source, intent)
    return matches[offset:offset + limit], len(matches)

def browse(library, rows, output_dir, limit=24, offset=0, sampling="spread"):
    """Create source-bound contact sheets outside the read-only library."""
    if not 1 <= limit <= 50 or offset < 0 or sampling not in {"spread", "page"}:
        raise ValueError("browse requires limit 1..50, offset >= 0 and spread/page sampling")
    if sampling == "spread" and offset:
        raise ValueError("offset is only for page sampling")
    if not rows:
        raise ValueError("No candidates; broaden the data intent or query")
    target = Path(output_dir).expanduser().resolve()
    protected = [library.resolve(), ROOT.resolve()]
    for row in rows:
        sources = [{"source_path": row.get("path"), "relative": row.get("relative")}]
        sources += row.get("human_curation", {}).get("selected_sources", [])
        for source in sources:
            source_path = source.get("source_path")
            if source_path and Path(source_path).is_absolute():
                protected.append(Path(source_path).resolve().parent)
                relative = source.get("relative")
                if relative and not Path(relative).is_absolute() and ".." not in Path(relative).parts:
                    source_root = Path(source_path).resolve()
                    for _ in Path(relative).parts:
                        source_root = source_root.parent
                    protected.append(source_root)
    if any(target == p or target.is_relative_to(p) for p in protected):
        raise ValueError("Browse output must be outside the library, skill and original source folders")
    count = min(limit, len(rows))
    if sampling == "spread":
        positions = [round(i * (len(rows) - 1) / (count - 1)) for i in range(count)] if count > 1 else [0]
    else:
        positions = list(range(offset, min(offset + limit, len(rows))))
    if not positions:
        raise ValueError("Browse offset is beyond the candidates")
    # Validate all original bindings before creating output, then render only
    # explicit previews/thumbnails. Rendering is not a completed visual review.
    selected = [rows[i] for i in positions]
    for row in selected:
        inspect_row(library, row, verify=True)
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError as exc:
        raise ValueError("browse needs Pillow; use the offline gallery if unavailable") from exc
    target.mkdir(parents=True, exist_ok=False)
    font_file = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/msyh.ttc"
    font = ImageFont.truetype(str(font_file), 20) if font_file.is_file() else ImageFont.load_default()
    items, sheets = [], []
    for start in range(0, len(selected), 12):
        batch = selected[start:start + 12]
        canvas = Image.new("RGB", (1800, 470 * ((len(batch) + 2) // 3)), "#edf1f5")
        draw = ImageDraw.Draw(canvas)
        for j, row in enumerate(batch):
            x, y = (j % 3) * 600, (j // 3) * 470
            warning = bool(row.get("human_curation", {}).get("decode_warning"))
            label = f"{row['id']} | {row['category_code']} | {'HUMAN' if human_selected(row) else 'SUPPLEMENT/HISTORY'}"
            draw.text((x + 10, y + 8), label, font=font, fill="#203143")
            display = inside(library, row.get("thumbnail") or row.get("preview_path") or row["library_path"])
            error = None
            try:
                with Image.open(display) as im:
                    tile = ImageOps.contain(im.convert("RGB"), (580, 385))
                canvas.paste(tile, (x + (600 - tile.width) // 2, y + 40 + (385 - tile.height) // 2))
            except (OSError, ValueError) as exc:
                error = str(exc)
                draw.text((x + 15, y + 190), "PREVIEW UNAVAILABLE", font=font, fill="#8c3b20")
            if warning or error:
                draw.text((x + 10, y + 432), "SOURCE DECODE WARNING" if warning else "VIEW ORIGINAL SEPARATELY", font=font, fill="#9c5310")
            items.append({"id": row["id"], "candidate_position": positions[start+j], "sha256": row["sha256"],
                "original_path": str(inside(library, row["library_path"])), "display_path": str(display),
                "display_sha256": sha(display) if display.is_file() else None, "decode_warning": warning,
                "preview_error": error, "sheet": f"sheet-{start//12+1:02d}.jpg", "cell": j + 1})
        name = f"sheet-{start//12+1:02d}.jpg"
        canvas.save(target / name, quality=92)
        sheets.append(str(target / name))
    result = {"candidate_count": len(rows), "displayed": len(items), "sampling": sampling, "offset": offset,
        "sheets": sheets, "items": items, "visual_inspection_performed": False,
        "boundary": "Overview only; inspect original panels, axes and legends before transferring visual forms or colors. Spread sampling is not a quality ranking."}
    (target / "manifest.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

def inspect_row(library, row, verify=False):
    path = inside(library, row["library_path"])
    actual = None
    if verify:
        if not path.is_file():
            raise ValueError("Selected image missing: " + str(path))
        actual = sha(path)
        if actual.lower() != row["sha256"].lower():
            raise ValueError("Selected image hash changed: " + row["id"])
    card = cards().get(row["id"])
    stale = bool(card and card.get("sha256") != row["sha256"])
    return {"id": row["id"], "title": row.get("title"), "category_code": row["category_code"], "tier": row["tier"],
        "library_path": row["library_path"], "path": str(path), "sha256": row["sha256"], "exists": path.is_file(), "bytes_verified": verify,
        "source_status": row.get("source_status", "unknown"), "license_status": row.get("license_status", "unknown"),
        "learn": row.get("learn"), "use_for": row.get("use_for"), "reference_note": row.get("reference_note"), "boundary": row.get("boundary"),
        "metadata": row.get("metadata", {}), "visual_observation": None if stale else card,
        "human_curation": row.get("human_curation"), "human_selected": human_selected(row),
        "display_category": row.get("human_display_category", row.get("category")),
        "preview_path": str(inside(library, row["preview_path"])) if row.get("preview_path") else None,
        "preview_note": row.get("preview_note"), "historical_curation": row.get("historical_curation"),
        "observation_stale": stale, "current_task_visual_inspection": "not_performed_by_this_script", "editable_template": False}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["stats", "search", "inspect", "intents", "browse"])
    ap.add_argument("--root")
    ap.add_argument("--query", default="")
    ap.add_argument("--category")
    ap.add_argument("--tier", choices=sorted(TIERS), default="selected")
    ap.add_argument("--source", choices=["geo", "nature"])
    ap.add_argument("--limit", type=int)
    ap.add_argument("--intent", help="Cross-domain data/visual task; list with intents")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--output-dir", help="New contact-sheet directory outside source/library/skill")
    ap.add_argument("--sampling", choices=["spread", "page"], default="spread")
    ap.add_argument("--id", action="append", default=[])
    args = ap.parse_args()
    try:
        if args.command == "intents":
            print(json.dumps(intent_catalog(), ensure_ascii=False, indent=2))
            return 0
        limit = args.limit if args.limit is not None else (24 if args.command == "browse" else 5)
        library, index, data = load(args.root)
        result = {"schema_version": "1.0", "library_root": str(library), "index_path": str(index), "index_sha256": sha(index), "boundary": BOUNDARY}
        if args.command == "stats":
            from collections import Counter
            result.update(records=len(data), tiers=dict(Counter(d["tier"] for d in data)), categories=dict(Counter(d["category_code"] for d in data)),
                human_selected_unique_images=sum(human_selected(d) for d in data),
                human_selected_files=sum(d.get("human_curation", {}).get("selected_file_count", 0) for d in data if human_selected(d)),
                decode_warning_images=sum(bool(d.get("human_curation", {}).get("decode_warning")) for d in data if human_selected(d)))
        elif args.command == "search":
            selected, total = search(data, args.query, args.category, args.tier, args.source, limit, args.intent, args.offset)
            result.update(total=total, offset=args.offset, intent=args.intent, items=[inspect_row(library, d) for d in selected])
        elif args.command == "browse":
            if not args.output_dir:
                raise ValueError("browse requires a new --output-dir")
            rows = ranked_matches(data, args.query, args.category, args.tier, args.source, args.intent)
            result.update(browse(library, rows, args.output_dir, limit, args.offset, args.sampling))
            result.update(intent=args.intent, query=args.query, tier=args.tier)
            (Path(args.output_dir).expanduser().resolve() / "manifest.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            if not args.id:
                raise ValueError("inspect requires at least one --id")
            selected = []
            for name in dict.fromkeys(args.id):
                found = [d for d in data if d["id"].casefold() == name.casefold()]
                if not found:
                    found = [d for d in data if any(isinstance(a, dict) and str(a.get("id", "")).casefold() == name.casefold() for a in d.get("aliases", []))]
                if len(found) != 1:
                    raise ValueError("Unknown or ambiguous figure ID: " + name)
                if found[0] not in selected:
                    selected.append(found[0])
            result["items"] = [inspect_row(library, d, verify=True) for d in selected]
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"error": str(exc), "boundary": BOUNDARY}, ensure_ascii=False))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
