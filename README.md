# Sina Ghelichkhani — Engineering Maker Portfolio

Static site. No build step is needed to serve it: `index.html`, `assets/`, `data/`
and `media/` are the whole deployable site.

## Layout

```
index.html            page shell
assets/styles.css     design tokens + all styling
assets/app.js         grid, filters, and the project gallery
data/projects.js      GENERATED — project data + media manifest
media/                GENERATED — web-optimised photos, videos and posters
build/projects.py     SOURCE OF TRUTH: titles, copy, tags, media order
build/build.py        turns ImagesFinal/ + projects.py into media/ and data/projects.js
ImagesFinal/          original camera files (git-ignored, keep locally)
```

## Editing content

Change titles, descriptions, tags or media order in **`build/projects.py`**, then:

```bash
python3 build/build.py
```

Check nothing was dropped without touching any files:

```bash
python3 build/build.py --audit
```

The audit fails loudly if a project references a file that is not on disk, if a
file is used in two places, or if something in `ImagesFinal/` is neither used
nor listed in `EXCLUDED`.

## Media naming rules

`build/projects.py` lists files in display order, mirroring the convention used
in `ImagesFinal/`:

| In the filename | Meaning |
|---|---|
| a number | position in the gallery |
| `N.5` | shares one slot with its neighbour, shown as a split pair |
| `Thumbnail` | card image only, not a gallery slot |

A slot listed as `["a.png", "b.png"]` in `projects.py` renders as a split pair.

## What the build does

- applies EXIF rotation, then resizes to 1800 px and re-encodes as progressive JPEG
- writes a 4:3 card crop and a filmstrip thumbnail for every item
- **re-encodes every HEVC and `.MOV` clip to H.264 in an MP4 container** — Chrome
  and Firefox cannot decode HEVC, so the originals played on Safari only
- pulls a poster frame out of each video so nothing loads until it is opened

## Local preview

```bash
python3 -m http.server 8777
```

Then open <http://localhost:8777>.

## Deploying

GitHub Pages serves the repository root. `index.html` and `.nojekyll` are both
at the root, so pushing to the default branch is all that is required.
