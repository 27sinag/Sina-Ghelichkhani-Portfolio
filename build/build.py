#!/usr/bin/env python3
"""Builds web-optimised media + data/projects.js from ImagesFinal/ and build/projects.py."""
import json, os, re, shutil, subprocess, sys, hashlib
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC  = os.path.join(ROOT, "ImagesFinal")
OUT  = os.path.join(ROOT, "media")
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, os.path.join(ROOT, "build"))
import projects as CFG

VIDEO_EXT = {".mov", ".mp4", ".m4v"}
FULL_MAX, CARD_W, CARD_H, STRIP_W, STRIP_H = 1800, 1100, 825, 320, 240
AUDIT_ONLY = "--audit" in sys.argv

# ---------------------------------------------------------------- audit ----
def flat(media):
    for s in media:
        if isinstance(s, (list, tuple)):
            yield from s
        else:
            yield s

on_disk = {f for f in os.listdir(SRC) if not f.startswith(".")}
used, dupes = set(), []
for p in CFG.P:
    for f in flat(p["media"]):           # a gallery slot may appear only once
        if f in used: dupes.append(f)
        used.add(f)
    used.update(p.get("thumb") or [])    # a card image may re-use a gallery still
missing   = sorted(f for f in used if f not in on_disk)
unused    = sorted(f for f in on_disk if f not in used and f not in CFG.EXCLUDED)
print(f"source files: {len(on_disk)}   referenced: {len(used)}   excluded: {len(CFG.EXCLUDED)}")
if dupes:   print("  DUPLICATE refs :", dupes)
if missing: print("  MISSING on disk:", missing)
if unused:  print("  UNUSED on disk :", unused)
if not (dupes or missing or unused): print("  ✓ every file accounted for")
if AUDIT_ONLY: sys.exit(1 if (dupes or missing) else 0)

# --------------------------------------------------------------- helpers ----
def load(path):
    im = ImageOps.exif_transpose(Image.open(path))
    return im.convert("RGB")

def save_jpg(im, dest, q):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    im.save(dest, "JPEG", quality=q, optimize=True, progressive=True)

def fit(im, longest):
    im = im.copy(); im.thumbnail((longest, longest), Image.LANCZOS); return im

def cover(im, w, h):
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.45))

def poster_for_video(src, dest_base):
    """Pull a representative frame out of a video via QuickLook."""
    tmp = os.path.join(OUT, "_tmp"); os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
    subprocess.run(["qlmanage", "-t", "-s", "1600", "-o", tmp, src],
                   capture_output=True)
    got = [f for f in os.listdir(tmp) if f.lower().endswith(".png")]
    if not got: return None
    im = load(os.path.join(tmp, got[0]))
    save_jpg(fit(im, FULL_MAX), dest_base + ".jpg", 82)
    save_jpg(cover(im, STRIP_W, STRIP_H), dest_base + "-s.jpg", 74)
    return im

def video_codec(path):
    """Walk the ISO-BMFF boxes to the sample description and read the real fourcc.
    Matters because Chrome and Firefox cannot decode HEVC, and half these clips are."""
    import struct
    found = []
    with open(path, "rb") as f:
        f.seek(0, 2); flen = f.tell(); f.seek(0)
        def walk(end):
            while f.tell() < end - 8:
                start = f.tell()
                hdr = f.read(8)
                if len(hdr) < 8: return
                size, typ = struct.unpack(">I4s", hdr)
                typ = typ.decode("latin1", "replace")
                if size == 1: size = struct.unpack(">Q", f.read(8))[0]
                elif size == 0: size = end - start
                if size < 8: return
                if typ in ("moov", "trak", "mdia", "minf", "stbl"):
                    walk(start + size)
                elif typ == "stsd":
                    f.seek(start + 16)
                    found.append(f.read(8)[4:].decode("latin1", "replace"))
                f.seek(start + size)
        walk(flen)
    if any(c in ("hvc1", "hev1") for c in found): return "hevc"
    if any(c == "avc1" for c in found): return "avc1"
    return "?"

def transcode(src, dest):
    subprocess.run(["avconvert", "--source", src, "--output", dest,
                    "--preset", "Preset960x540", "--replace"],
                   capture_output=True, check=True)

# ----------------------------------------------------------------- build ----
os.makedirs(OUT, exist_ok=True)
manifest, stats = [], {"img": 0, "copy": 0, "xcode": 0}

def process(src_name, slug, idx):
    """-> media item dict"""
    src = os.path.join(SRC, src_name)
    ext = os.path.splitext(src_name)[1].lower()
    base = f"{slug}/{idx:02d}"
    if ext in VIDEO_EXT:
        dest = os.path.join(OUT, base + ".mp4")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        codec = video_codec(src)
        # HEVC is undecodable in Chrome/Firefox, and a .MOV is a QuickTime container
        # rather than a real MP4 — both get re-encoded to plain H.264/AAC in MP4.
        if codec == "hevc" or ext == ".mov":
            transcode(src, dest); stats["xcode"] += 1
            note = "transcoded HEVC->H.264" if codec == "hevc" else "remuxed MOV->MP4"
        else:
            shutil.copy2(src, dest); stats["copy"] += 1; note = "copied H.264"
        pim = poster_for_video(src, os.path.join(OUT, base))
        w, h = (pim.size if pim else (16, 9))
        manifest.append((src_name, base + ".mp4", note))
        return {"kind": "video", "src": f"media/{base}.mp4",
                "poster": f"media/{base}.jpg", "strip": f"media/{base}-s.jpg",
                "w": w, "h": h}
    im = load(src)
    save_jpg(fit(im, FULL_MAX), os.path.join(OUT, base + ".jpg"), 82)
    save_jpg(cover(im, STRIP_W, STRIP_H), os.path.join(OUT, base + "-s.jpg"), 74)
    stats["img"] += 1
    manifest.append((src_name, base + ".jpg", "optimised"))
    w, h = fit(im, FULL_MAX).size
    return {"kind": "image", "src": f"media/{base}.jpg",
            "strip": f"media/{base}-s.jpg", "w": w, "h": h}

def card_image(item_src, slug, tag):
    """4:3 card crop written next to the media."""
    im = load(os.path.join(SRC, item_src))
    dest = os.path.join(OUT, f"{slug}/card{tag}.jpg")
    save_jpg(cover(im, CARD_W, CARD_H), dest, 84)
    return f"media/{slug}/card{tag}.jpg"

out_projects = []
for p in CFG.P:
    slug = p["slug"]
    slots, idx = [], 1
    for slot in p["media"]:
        if isinstance(slot, (list, tuple)):
            items = [process(s, slug, idx + i) for i, s in enumerate(slot)]
            slots.append({"split": True, "items": items}); idx += len(slot)
        else:
            slots.append({"split": False, "items": [process(slot, slug, idx)]}); idx += 1

    # card media: explicit thumb override, else the first still in the gallery
    if p.get("thumb"):
        card = [card_image(f, slug, "" if len(p["thumb"]) == 1 else str(i + 1))
                for i, f in enumerate(p["thumb"])]
    else:
        first = slots[0]
        if first["split"]:
            card = [card_image(f, slug, str(i + 1))
                    for i, f in enumerate(flat([p["media"][0]]))]
        else:
            src_name = list(flat(p["media"]))[0]
            if os.path.splitext(src_name)[1].lower() in VIDEO_EXT:
                # no still available: fall back to the video's poster frame
                card = [first["items"][0]["poster"]]
            else:
                card = [card_image(src_name, slug, "")]

    out_projects.append({
        "slug": slug, "title": p["title"], "subtitle": p.get("subtitle", ""),
        "tagline": p.get("tagline", ""), "cat": p["cat"], "status": p.get("status", ""),
        "tags": p.get("tags", []), "specs": p.get("specs", []), "body": p["body"],
        "card": card, "slots": slots,
    })
    print(f"  {slug:24s} {len(slots)} slots")

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "projects.js"), "w") as fh:
    fh.write("// Generated by build/build.py — edit build/projects.py instead.\n")
    fh.write("window.CATEGORIES = " + json.dumps([{"id": a, "label": b} for a, b in CFG.CATEGORIES], indent=1) + ";\n")
    fh.write("window.PROJECTS = " + json.dumps(out_projects, indent=1) + ";\n")

shutil.rmtree(os.path.join(OUT, "_tmp"), ignore_errors=True)
with open(os.path.join(ROOT, "build", "manifest.txt"), "w") as fh:
    for a, b, c in manifest: fh.write(f"{a}\t->\tmedia/{b}\t({c})\n")

size = sum(os.path.getsize(os.path.join(r, f))
           for r, _, fs in os.walk(OUT) for f in fs)
print(f"\nimages {stats['img']}  videos copied {stats['copy']}  transcoded {stats['xcode']}")
print(f"media/ total: {size/1048576:.1f} MB  (source ImagesFinal/ is 346 MB)")
