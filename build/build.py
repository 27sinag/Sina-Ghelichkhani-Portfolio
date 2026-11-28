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
import studies
STUDIES = studies.S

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
bad_studies = [k for k in STUDIES if k not in {p["slug"] for p in CFG.P}]
if bad_studies: print("  STUDY with no matching project:", bad_studies)
if AUDIT_ONLY: sys.exit(1 if (dupes or missing or bad_studies) else 0)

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
manifest, stats = [], {"img": 0, "copy": 0, "xcode": 0, "cached": 0}

# Video transcodes and CAD turntables are slow, so remember what each output was
# built from and skip it when the source has not changed.
CACHE_PATH = os.path.join(ROOT, "build", ".cache.json")
try:
    CACHE = json.load(open(CACHE_PATH))
except Exception:
    CACHE = {}
NEW_CACHE = {}

def stamp(paths, extra=""):
    h = hashlib.sha1(extra.encode())
    for q in paths:
        st = os.stat(q)
        h.update(f"{os.path.basename(q)}|{st.st_size}|{int(st.st_mtime)}".encode())
    return h.hexdigest()

def process(src_name, slug, idx):
    """-> media item dict"""
    src = os.path.join(SRC, src_name)
    ext = os.path.splitext(src_name)[1].lower()
    base = f"{slug}/{idx:02d}"
    if ext in VIDEO_EXT:
        dest = os.path.join(OUT, base + ".mp4")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        key, sig = "video:" + base, stamp([src], "v2")
        NEW_CACHE[key] = sig
        if CACHE.get(key) == sig and all(os.path.exists(os.path.join(OUT, base + e))
                                         for e in (".mp4", ".jpg", "-s.jpg")):
            stats["cached"] += 1
            pw, ph = Image.open(os.path.join(OUT, base + ".jpg")).size
            manifest.append((src_name, base + ".mp4", "cached"))
            return {"kind": "video", "src": f"media/{base}.mp4",
                    "poster": f"media/{base}.jpg", "strip": f"media/{base}-s.jpg",
                    "w": pw, "h": ph}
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

# ------------------------------------------------------------- CAD spins ----
CAD_SRC = os.path.join(ROOT, "CAD Pictures")
CAD_MAX = 1100          # longest edge of a processed frame

def cad_order(names):
    """macOS screenshots sort by their timestamp; anything else sorts naturally."""
    def ts(n):
        m = re.search(r"at (\d+)\.(\d+)\.(\d+)\s*([AP]M)?", n.replace("\u202f", " "))
        if not m: return None
        h, mi, sec = int(m[1]), int(m[2]), int(m[3])
        if m[4]: h = h % 12 + (12 if m[4] == "PM" else 0)
        return h * 3600 + mi * 60 + sec
    if all(ts(n) is not None for n in names):
        return sorted(names, key=ts)
    nat = lambda n: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", n)]
    return sorted(names, key=nat)

def cad_background(rgb, mode):
    """Boolean mask of the white Onshape backdrop.
    'all'   - every pure-white pixel (right for open frames you can see through)
    'outer' - only white connected to the border (right for solid white parts,
              whose highlights would otherwise be punched out as holes)"""
    import numpy as np
    from PIL import ImageDraw, ImageOps
    white = np.asarray(rgb).min(axis=2) >= 250
    if mode != "outer":
        return white
    m = ImageOps.expand(Image.fromarray((white * 255).astype("uint8")), 1, 255)
    ImageDraw.floodfill(m, (0, 0), 128)
    return np.asarray(m)[1:-1, 1:-1] == 128

def build_cad(p):
    """Turn a folder of Onshape screenshots into a registered turntable:
    cNN.webp = cut-out colour render, lNN.webp = blueprint line art."""
    import numpy as np
    from PIL import ImageFilter
    folder = os.path.join(CAD_SRC, p["cad"])
    if not os.path.isdir(folder):
        print(f"  ! {p['slug']}: CAD folder not found: {p['cad']}"); return None
    names = cad_order([f for f in os.listdir(folder)
                       if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))])
    if len(names) < 2: return None
    sweep, mode = int(p.get("cad_sweep", 360)), p.get("cad_key", "all")
    paths = [os.path.join(folder, n) for n in names]
    rel = f"{p['slug']}/cad"
    dest = os.path.join(OUT, rel)
    key, sig = "cad:" + p["slug"], stamp(paths, f"v3|{sweep}|{mode}|{CAD_MAX}")
    meta_path = os.path.join(dest, "meta.json")
    NEW_CACHE[key] = sig
    if CACHE.get(key) == sig and os.path.exists(meta_path):
        stats["cached"] += 1
        return json.load(open(meta_path))

    ims = [Image.open(q).convert("RGB") for q in paths]
    # Frames captured with the same screen region are already registered to
    # Onshape's rotation pivot, so they are kept pixel-aligned. A stray frame of
    # another size was zoomed or panned differently and would make the spin jump.
    sizes = [im.size for im in ims]
    common = max(set(sizes), key=sizes.count)
    keep = [i for i, z in enumerate(sizes) if z == common]
    for i in sorted(set(range(len(ims))) - set(keep)):
        print(f"  ! {p['slug']}: skipping CAD frame '{names[i]}' - {sizes[i]} differs from the rest {common}")
    ims = [ims[i] for i in keep]
    bgs = [cad_background(im, mode) for im in ims]

    # a full turn that ends where it began would show the same pose twice
    if sweep >= 360 and len(ims) > 3:
        tiny = lambda b: np.asarray(Image.fromarray((~b * 255).astype("uint8")).resize((64, 64))).astype(int)
        d_last, d_step = np.abs(tiny(bgs[0]) - tiny(bgs[-1])).mean(), np.abs(tiny(bgs[0]) - tiny(bgs[1])).mean()
        if d_last < d_step * 0.6:
            ims.pop(); bgs.pop()

    # one crop box for the whole set keeps the registration intact
    any_fg = np.zeros(bgs[0].shape, bool)
    for b in bgs: any_fg |= ~b
    ys, xs = np.where(any_fg)
    pad = 14
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0),
           min(xs.max() + pad, common[0]), min(ys.max() + pad, common[1]))
    scale = min(1.0, CAD_MAX / max(box[2] - box[0], box[3] - box[1]))
    W, H = round((box[2] - box[0]) * scale), round((box[3] - box[1]) * scale)

    shutil.rmtree(dest, ignore_errors=True); os.makedirs(dest)
    for i, (im, bg) in enumerate(zip(ims, bgs)):
        rgb = im.crop(box).resize((W, H), Image.LANCZOS)
        alpha = Image.fromarray((~bg * 255).astype("uint8")).crop(box)
        alpha = alpha.filter(ImageFilter.MinFilter(3)).resize((W, H), Image.LANCZOS) \
                     .filter(ImageFilter.GaussianBlur(0.5))
        col = rgb.convert("RGBA"); col.putalpha(alpha)
        col.save(os.path.join(dest, f"c{i:02d}.webp"), "WEBP", quality=82, method=5)

        g = np.asarray(rgb.convert("L")).astype("float32")
        e = np.maximum(np.abs(np.diff(g, axis=1, prepend=g[:, :1])),
                       np.abs(np.diff(g, axis=0, prepend=g[:1, :])))
        la = Image.fromarray((np.clip((e - 12) / 46, 0, 1) * 255).astype("uint8")) \
                  .filter(ImageFilter.GaussianBlur(0.45))
        line = Image.new("RGBA", (W, H), (186, 198, 255, 0)); line.putalpha(la)
        line.save(os.path.join(dest, f"l{i:02d}.webp"), "WEBP", quality=78, method=5, exact=True)
    meta = {"dir": f"media/{rel}", "n": len(ims), "w": W, "h": H, "sweep": sweep}
    json.dump(meta, open(meta_path, "w"))
    stats["cad"] = stats.get("cad", 0) + 1
    return meta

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
        "cad": build_cad(p) if p.get("cad") else None,
        "hero": bool(p.get("hero")),
        "notes": p.get("notes", []),
        "study": slug in STUDIES,
    })
    cad = out_projects[-1]["cad"]
    print(f"  {slug:24s} {len(slots)} slots" + (f"  + {cad['n']}-frame CAD spin" if cad else ""))

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "projects.js"), "w") as fh:
    fh.write("// Generated by build/build.py — edit build/projects.py instead.\n")
    fh.write("window.CATEGORIES = " + json.dumps([{"id": a, "label": b} for a, b in CFG.CATEGORIES], indent=1) + ";\n")
    fh.write("window.PROJECTS = " + json.dumps(out_projects, indent=1) + ";\n")

shutil.rmtree(os.path.join(OUT, "_tmp"), ignore_errors=True)
json.dump(NEW_CACHE, open(CACHE_PATH, "w"), indent=1)

# Stamp a content hash onto every local CSS/JS link, so browsers (and GitHub
# Pages' 10-minute cache) fetch the new file after each change.
def bust_html(html):
    def bust(m):
        attr, path = m.group(1), m.group(2)
        full = os.path.join(ROOT, path)
        if not os.path.exists(full): return m.group(0)
        v = hashlib.sha1(open(full, "rb").read()).hexdigest()[:10]
        return f'{attr}="{path}?v={v}"'
    return re.sub(r'(src|href)="((?:assets|data)/[^"?]+\.(?:js|css))(?:\?v=[0-9a-f]+)?"', bust, html)

index_path = os.path.join(ROOT, "index.html")
html = open(index_path).read()
new_html = bust_html(html)
if new_html != html:
    open(index_path, "w").write(new_html)
    print("index.html: asset versions updated")

# ------------------------------------------------------------ case studies ----
import study_page
pages = study_page.build_all(CFG.P, out_projects, STUDIES, ROOT, html, bust_html, stamp, CACHE, NEW_CACHE, stats)
print(f"case-study pages: {pages}")
json.dump(NEW_CACHE, open(CACHE_PATH, "w"), indent=1)

with open(os.path.join(ROOT, "build", "manifest.txt"), "w") as fh:
    for a, b, c in manifest: fh.write(f"{a}\t->\tmedia/{b}\t({c})\n")

size = sum(os.path.getsize(os.path.join(r, f))
           for r, _, fs in os.walk(OUT) for f in fs)
print(f"\nimages {stats['img']}  videos copied {stats['copy']}  transcoded {stats['xcode']}"
      f"  CAD spins built {stats.get('cad', 0)}  reused from cache {stats['cached']}")
print(f"media/ total: {size/1048576:.1f} MB  (source ImagesFinal/ is 346 MB)")
