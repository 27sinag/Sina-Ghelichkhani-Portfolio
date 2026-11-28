# Sina Ghelichkhani — Engineering Maker Portfolio

Static site. No build step is needed to serve it: `index.html`, `assets/`, `data/`
and `media/` are the whole deployable site.

## Layout

```
index.html            page shell
assets/styles.css     design tokens + all styling
assets/app.js         grid, filters, and the project gallery
assets/turntable.js   canvas player for CAD frame sequences
assets/motion.js      scroll + pointer animation (hero, showcases, reveals)
data/projects.js      GENERATED — project data + media manifest
media/                GENERATED — web-optimised photos, videos and posters
build/projects.py     SOURCE OF TRUTH: titles, copy, tags, media order
build/build.py        turns ImagesFinal/ + projects.py into media/ and data/projects.js
ImagesFinal/          original camera files (git-ignored, keep locally)
CAD Pictures/         raw Onshape screenshots, one folder per model (git-ignored)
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

## Adding a project, photos or a CAD turntable

1. **Photos / videos** — drop them in `ImagesFinal/` using the naming rules
   below, then list them in that project's `media=[...]` in `build/projects.py`
   (or add a new `dict(...)` entry for a new project; its position in the list
   is its position on the page).
2. **CAD turntable** — make a folder in `CAD Pictures/` and fill it with Onshape
   screenshots taken while rotating the model in steps. Then add to the project:

   ```python
   cad="My Folder Name", cad_sweep=360,   # 360 = full turn, 180 = half turn
   ```

   Any project with `cad=` automatically gets a pinned scroll showcase
   (blueprint -> CAD -> as built), a turn in the hero, a "360 CAD" badge, and an
   interactive spin viewer as the last slot of its gallery.
3. Run `python3 build/build.py`. Only new or changed files are processed.

Tips for CAD screenshots:
- Capture the **same screen region** every time (Cmd+Shift+5 remembers it) and
  do not zoom or pan between shots. Frames of a different size are skipped,
  because they would make the model jump.
- Keep the white Onshape background; it is what gets cut away.
- Frames play in timestamp order, so shoot them in rotation order.
- More frames = smoother spin. 24 for a full turn works well.
- If a white part shows see-through holes, add `cad_key="outer"` (only the
  white connected to the image border is removed).

## Case studies

Any project with an entry in `build/studies.py` gets its own page at
`projects/<slug>/`. On the home page, its card and showcase link to that page
instead of opening the gallery.

1. Put the photos in `Case Study Pictures/<slug>/` (or reuse any file in
   `ImagesFinal/`). Refer to them by name, without the extension.
2. Write the entry in `build/studies.py`: role, stats, goal, decisions,
   annotated photos ("look"), photo sections, result, problems and fixes, and
   what you'd improve. Every field except `goal`, `hero` and `result` is optional.
3. For pins on a photo, open `http://localhost:8777/projects/<slug>/?pins` and
   click the photo. The page shows the `(x, y)` to paste into the pin.
4. Run `python3 build/build.py`.

Smaller projects can use `notes=[("Heading", "text"), ...]` in
`build/projects.py` instead. The notes appear under the description in the
gallery.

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
