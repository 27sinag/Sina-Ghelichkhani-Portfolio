# -*- coding: utf-8 -*-
"""Renders projects/<slug>/index.html for every case study in build/studies.py.

Pages are plain static HTML (readable without JavaScript, indexable, shareable).
They borrow the header, footer and gallery lightbox from index.html so the two
never drift apart, and use <base href="../../"> so every asset path is the same
as on the home page.
"""
import os, re, json, shutil
from html import escape as E
from PIL import Image, ImageOps

PHOTO_MAX, PHOTO_MID = 1800, 960
EXTS = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".JPG", ".JPEG", ".PNG")


def _find(root, slug, name):
    for folder in (os.path.join(root, "Case Study Pictures", slug), os.path.join(root, "ImagesFinal")):
        if os.path.splitext(name)[1] and os.path.exists(os.path.join(folder, name)):
            return os.path.join(folder, name)
        for ext in EXTS:
            q = os.path.join(folder, name + ext)
            if os.path.exists(q):
                return q
    raise FileNotFoundError(f"case study '{slug}': no picture named '{name}' in Case Study Pictures/{slug}/ or ImagesFinal/")


def _safe(name):
    return re.sub(r"[^a-z0-9]+", "-", os.path.splitext(name)[0].lower()).strip("-")


def _photo(root, slug, name, stamp, CACHE, NEW_CACHE, stats):
    src = _find(root, slug, name)
    rel = f"media/{slug}/study/{_safe(name)}"
    out = os.path.join(root, rel)
    key, sig = "study:" + rel, stamp([src], f"s1|{PHOTO_MAX}|{PHOTO_MID}")
    NEW_CACHE[key] = sig
    if not (CACHE.get(key) == sig and os.path.exists(out + ".jpg") and os.path.exists(out + "-m.jpg")):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        for suffix, size, q in (("", PHOTO_MAX, 82), ("-m", PHOTO_MID, 80)):
            c = im.copy(); c.thumbnail((size, size), Image.LANCZOS)
            c.save(out + suffix + ".jpg", "JPEG", quality=q, optimize=True, progressive=True)
        stats["study"] = stats.get("study", 0) + 1
    else:
        stats["cached"] += 1
    w, h = Image.open(out + ".jpg").size
    return {"src": rel + ".jpg", "mid": rel + "-m.jpg", "w": w, "h": h}


def _img(ph, alt, cls="", eager=False, sizes="(max-width: 900px) 100vw, 60vw"):
    return (f'<img{" class=%s" % chr(34) + cls + chr(34) if cls else ""} src="{ph["mid"]}" '
            f'srcset="{ph["mid"]} {min(ph["w"], PHOTO_MID)}w, {ph["src"]} {ph["w"]}w" sizes="{sizes}" '
            f'width="{ph["w"]}" height="{ph["h"]}" alt="{E(alt)}"'
            f'{" fetchpriority=" + chr(34) + "high" + chr(34) if eager else " decoding=" + chr(34) + "async" + chr(34) + " loading=" + chr(34) + "lazy" + chr(34)}>')


def _cut(html, start, end):
    i = html.index(start); j = html.index(end, i) + len(end)
    return html[i:j]


def build_all(P, out_projects, STUDIES, root, index_html, bust_html, stamp, CACHE, NEW_CACHE, stats):
    projects_dir = os.path.join(root, "projects")
    # clear pages for studies that no longer exist
    if os.path.isdir(projects_dir):
        for d in os.listdir(projects_dir):
            if d not in STUDIES and os.path.isdir(os.path.join(projects_dir, d)):
                shutil.rmtree(os.path.join(projects_dir, d))

    header = _cut(index_html, '<header class="site-header"', "</header>")
    header = header.replace('href="#top"', 'href="./"', 1)
    mobile = _cut(index_html, '<div class="mobile-nav"', "</div>")
    lightbox = _cut(index_html, "<!-- Project gallery -->", "</noscript>")
    lightbox = re.sub(r"<noscript>.*?</noscript>", "", lightbox, flags=re.S)
    head_links = re.findall(r'<link (?:rel="(?:preconnect|stylesheet|icon|apple-touch-icon)")[^>]*>', index_html)
    scripts = re.findall(r'<script src="[^"]+"></script>', index_html)

    order = [p["slug"] for p in P if p["slug"] in STUDIES]
    by_slug = {p["slug"]: p for p in P}
    built = {p["slug"]: p for p in out_projects}

    for n, slug in enumerate(order):
        p, s, b = by_slug[slug], STUDIES[slug], built[slug]
        ph = lambda name: _photo(root, slug, name, stamp, CACHE, NEW_CACHE, stats)
        hero = ph(s["hero"])
        sec = []          # (id, label, inner html)

        # -- brief
        brief = f'<p class="st-lead">{E(s["goal"])}</p>'
        if s.get("constraints"):
            brief += '<h3 class="st-mini">Constraints</h3><ul class="st-chips">' + \
                     "".join(f"<li>{E(c)}</li>" for c in s["constraints"]) + "</ul>"
        if s.get("credit"):
            brief += f'<aside class="st-credit"><span>Credit</span><p>{E(s["credit"])}</p></aside>'
        sec.append(("brief", "The brief", brief))

        # -- decisions
        if s.get("decisions"):
            cards = "".join(
                f'<li class="st-dec" data-reveal><span class="st-dec-n">{i + 1:02d}</span>'
                f'<h3>{E(t)}</h3><p>{E(d)}</p></li>' for i, (t, d) in enumerate(s["decisions"]))
            sec.append(("decisions", "Key decisions", f'<ol class="st-decs">{cards}</ol>'))

        # -- annotated photos
        if s.get("look"):
            figs = []
            for f in s["look"]:
                im = ph(f["img"])
                pins, legend = [], []
                for k, pin in enumerate(f.get("pins", [])):
                    x, y, label = pin[0], pin[1], pin[2]
                    detail = pin[3] if len(pin) > 3 else ""
                    tip = f'<b>{E(label)}</b>' + (f'<span>{E(detail)}</span>' if detail else "")
                    edge = (" tip-left" if x > 70 else " tip-right" if x < 25 else "") + (" tip-below" if y < 30 else "")
                    pins.append(f'<button class="pin{edge}" type="button" style="left:{x}%;top:{y}%" data-k="{k}" '
                                f'aria-label="{E(label)}"><i>{k + 1}</i><span class="pin-tip">{tip}</span></button>')
                    legend.append(f'<li data-k="{k}"><i>{k + 1}</i><div><b>{E(label)}</b>'
                                  + (f'<span>{E(detail)}</span>' if detail else "") + "</div></li>")
                figs.append(
                    f'<figure class="st-look" data-reveal><div class="st-look-media">'
                    f'{_img(im, f["caption"])}{"".join(pins)}</div>'
                    f'<figcaption><p class="st-look-cap">{E(f["caption"])}</p>'
                    f'<ol class="st-legend">{"".join(legend)}</ol></figcaption></figure>')
            sec.append(("look", "Look closer",
                        '<p class="st-hint">Hover or tap the numbered points.</p>' + "".join(figs)))

        # -- extra photo sections
        for x in s.get("sections", []):
            figs = "".join(
                f'<figure class="st-fig" data-reveal>{_img(ph(name), cap, sizes="(max-width: 900px) 100vw, 45vw")}'
                f'<figcaption>{E(cap)}</figcaption></figure>' for name, cap in x["figs"])
            intro = f'<p class="st-intro">{E(x["intro"])}</p>' if x.get("intro") else ""
            sec.append((_safe(x["title"]), x["title"], f'{intro}<div class="st-figs">{figs}</div>'))

        # -- result
        sec.append(("result", "Result", f'<p class="st-result" data-reveal>{E(s["result"])}</p>'))

        # -- problems
        if s.get("problems"):
            rows = "".join(
                f'<li class="st-prob" data-reveal><div class="st-p"><span>Problem</span><p>{E(a)}</p></div>'
                f'<div class="st-arrow" aria-hidden="true">→</div>'
                f'<div class="st-f"><span>Fix</span><p>{E(b2)}</p></div></li>' for a, b2 in s["problems"])
            sec.append(("problems", "What went wrong", f'<ol class="st-probs">{rows}</ol>'))

        # -- improve
        if s.get("improve"):
            sec.append(("improve", "What I'd do differently",
                        '<ul class="st-improve">' + "".join(f"<li data-reveal>{E(t)}</li>" for t in s["improve"]) + "</ul>"))

        # -- CAD + gallery
        n_media = sum(len(sl["items"]) for sl in b["slots"])
        extra = ""
        if b.get("cad"):
            extra += (f'<div class="st-cad" data-reveal><div class="st-cad-stage"><canvas id="st-cad" '
                      f'aria-label="Rotating CAD model of the {E(p["title"])}" role="img"></canvas>'
                      f'<span class="st-cad-read" id="st-cad-read">θ 000°</span><span class="st-cad-drag">drag to spin</span></div>'
                      f'<div class="st-cad-copy"><h3>The CAD</h3><p>{b["cad"]["n"]} Onshape views stitched into a '
                      f'turntable. Drag it to spin the model.</p></div></div>')
        extra += (f'<div class="st-gallery-cta" data-reveal><div><h3>Full gallery</h3><p>{n_media} photos and videos '
                  f'from the build, in order.</p></div><button class="btn btn-primary" type="button" '
                  f'data-gallery="{slug}">Open the gallery</button></div>')
        sec.append(("more", "More", extra))

        body = "".join(
            f'<section class="st-sec" id="{sid}"><div class="st-sec-head" data-reveal>'
            f'<span class="st-num">{i + 1:02d}</span><h2>{E(label)}</h2></div>'
            f'<div class="st-sec-body">{inner}</div></section>'
            for i, (sid, label, inner) in enumerate(sec))

        toc = "".join(f'<a href="projects/{slug}/#{sid}">{E(label)}</a>' for sid, label, _ in sec[:-1])
        stats_html = "".join(f'<div data-reveal><dt>{E(v)}</dt><dd>{E(l)}</dd></div>' for v, l in s.get("stats", []))
        status = f'<span class="badge badge-live">{E(p["status"])}</span>' if p.get("status") else ""

        prev_s, next_s = order[n - 1] if n else None, order[n + 1] if n + 1 < len(order) else None
        def nav(sl, cls, word):
            if not sl: return "<span></span>"
            q = built[sl]
            return (f'<a class="st-nav-link {cls}" href="projects/{sl}/"><img src="{q["card"][0]}" alt="" loading="lazy">'
                    f'<span><small>{word}</small><b>{E(q["title"])}</b></span></a>')

        desc = f'{p["title"]} — {p.get("tagline", "")}. Case study from the engineering portfolio of Sina Ghelichkhani.'
        page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<base href="../../">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(p["title"])} — Sina Ghelichkhani</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="Sina Ghelichkhani">
<meta name="theme-color" content="#070a1c">
<meta property="og:type" content="article">
<meta property="og:title" content="{E(p["title"])} — Sina Ghelichkhani">
<meta property="og:description" content="{E(p.get("tagline", ""))}">
<meta property="og:image" content="{hero["src"]}">
<meta name="twitter:card" content="summary_large_image">
{chr(10).join(head_links)}
<link rel="stylesheet" href="assets/study.css">
</head>
<body class="is-study" data-slug="{slug}">

{header}

{mobile}

<div class="scroll-progress" id="scroll-progress" aria-hidden="true"></div>

<main class="study" id="top">
  <section class="st-hero container">
    <div class="st-hero-copy">
      <a class="st-back" href="./#work">← All projects</a>
      <p class="kicker">Case study · {E(s["meta"])}</p>
      <h1>{E(p["title"])}</h1>
      <p class="st-tagline">{E(p.get("tagline", ""))}</p>
      <p class="st-role"><span>My role</span>{E(s["role"])}</p>
      {status}
    </div>
    <figure class="st-hero-media">
      <span class="hv-corner tl"></span><span class="hv-corner tr"></span><span class="hv-corner bl"></span><span class="hv-corner br"></span>
      {_img(hero, p["title"], eager=True, sizes="(max-width: 900px) 100vw, 50vw")}
    </figure>
  </section>

  <div class="container">
    <dl class="st-stats">{stats_html}</dl>
  </div>
  <div class="st-toc-wrap"><nav class="st-toc" aria-label="On this page">{toc}</nav></div>

  <div class="container st-body">
{body}
  </div>

  <nav class="container st-nav" aria-label="More case studies">{nav(prev_s, "prev", "← Previous")}{nav(next_s, "next", "Next →")}</nav>
</main>

<footer class="site-footer">
  <p>© <span id="year"></span> Sina Ghelichkhani</p>
  <div class="footer-links">
    <a href="https://github.com/27sinag" target="_blank" rel="noopener">GitHub</a>
    <a href="./">Home</a>
    <a href="projects/{slug}/#top">Back to top ↑</a>
  </div>
</footer>

{lightbox}

{chr(10).join(scripts)}
<script src="assets/study.js"></script>
</body>
</html>
'''
        page = bust_html(page)
        dest = os.path.join(projects_dir, slug)
        os.makedirs(dest, exist_ok=True)
        open(os.path.join(dest, "index.html"), "w").write(page)
    return len(order)
