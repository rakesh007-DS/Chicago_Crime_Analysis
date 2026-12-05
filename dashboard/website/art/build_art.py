"""Turn the illustration sources in dashboard/website/art/source/ into crisp pixel-art assets.

    python -m dashboard.website.art.build_art

The sources are illustrations generated for this project from our own prompts (see dashboard/README.md).
Each one is resampled onto a real pixel grid, reduced to a limited palette and, for sprites, cut out from its
flat backdrop. The browser scales them up with image-rendering: pixelated, so every edge stays sharp.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ART = Path(__file__).resolve().parent
SRC = ART / "source"
OUT = ART.parent / "assets" / "images"
INK = (24, 32, 34)

# Small regions where the illustrations contained pseudo-lettering or a logo-like mark: (left, top, right, bottom)
# in source pixels, filled with the colour sampled just outside the box.
PATCHES = {
    "char-time": [(594, 408, 628, 442)],
    "scene-hq": [(28, 60, 92, 152), (134, 86, 200, 172)],
    "scene-street": [(692, 448, 752, 497), (861, 432, 927, 472)],
    "barricade": [(556, 326, 618, 344)],
}


def load(name):
    img = Image.open(SRC / f"{name}.jpg").convert("RGB")
    arr = np.asarray(img).copy()
    for l, t, r, b in PATCHES.get(name, []):
        ring = np.concatenate([arr[t - 3:t - 1, l:r].reshape(-1, 3), arr[b + 1:b + 3, l:r].reshape(-1, 3)])
        arr[t:b, l:r] = np.median(ring, axis=0)
    return Image.fromarray(arr)


# Role: mark the flat backdrop of a sprite as transparent
# Input: RGB array, colour tolerance
# Output: boolean mask, True where the pixel belongs to the subject
def subject_mask(rgb, tol=70):
    border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    bg = np.median(border, axis=0)
    near = np.linalg.norm(rgb.astype(float) - bg, axis=2) < tol
    labels, _ = ndimage.label(near)
    edge = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    keep = ~np.isin(labels, edge[edge > 0])
    # Enclosed gaps (between legs, under arms) are not connected to the border; clear those that match the backdrop.
    holes = near & keep
    hl, n = ndimage.label(holes)
    if n:
        sizes = ndimage.sum(holes, hl, range(1, n + 1))
        keep &= ~np.isin(hl, 1 + np.flatnonzero(sizes > 40))
    keep = ndimage.binary_opening(keep, iterations=1)
    labels, n = ndimage.label(keep)
    if n > 1:  # drop specks left by JPEG noise
        sizes = ndimage.sum(keep, labels, range(1, n + 1))
        keep = np.isin(labels, 1 + np.flatnonzero(sizes >= max(60, 0.002 * sizes.max())))
    return keep


# Role: resample an illustration onto its pixel grid and limit the palette
# Input: RGB PIL image, art-pixel size in source pixels, palette size, optional subject mask
# Output: RGBA PIL image at one pixel per art pixel
def pixelate(img, cell, colors, mask=None):
    w, h = img.size[0] // cell, img.size[1] // cell
    if mask is not None:  # the backdrop becomes ink, so edge pixels blend into an outline, not into magenta
        arr = np.asarray(img).copy()
        arr[~mask] = INK
        img = Image.fromarray(arr)
    small = img.resize((w, h), Image.Resampling.BOX)
    q = small.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGBA")
    if mask is not None:
        m = Image.fromarray((mask * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BOX)
        arr = np.asarray(q).copy()
        arr[..., 3] = (np.asarray(m) >= 128) * 255
        q = Image.fromarray(arr)
    return q


def trim(img, pad=1):
    box = img.getchannel("A").getbbox()
    if not box:
        return img
    l, t, r, b = box
    return img.crop((max(0, l - pad), max(0, t - pad), min(img.width, r + pad), min(img.height, b + pad)))


def save(img, rel):
    path = OUT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, lossless=True, method=6)
    return path


def sprite(name, rel, cell=4, colors=40, tol=70):
    img = load(name)
    mask = subject_mask(np.asarray(img), tol)
    return save(trim(pixelate(img, cell, colors, mask)), rel)


def scene(name, rel, cell=2, colors=64):
    return save(pixelate(load(name), cell, colors).convert("RGB"), rel)


# Role: seamless pixel cork texture; noise is smoothed with wrap-around edges, so tiles meet invisibly
# Input: output path, size in art pixels
# Output: written path
def cork(rel, w=320, h=180):
    rng = np.random.default_rng(11)
    field = ndimage.gaussian_filter(rng.random((h, w)), 1.1, mode="wrap")
    tones = np.array([(150, 98, 52), (178, 120, 66), (198, 142, 84), (212, 158, 98), (228, 180, 120)], dtype=np.uint8)
    idx = np.digitize(field, np.quantile(field, [0.08, 0.3, 0.68, 0.9]))
    out = tones[idx]
    out[rng.random((h, w)) < 0.015] = (112, 72, 38)
    return save(Image.fromarray(out), rel)


# Role: cut a sheet of separate props into one sprite per prop, in reading order
# Input: source name, output names, art-pixel size
# Output: list of written paths
def sheet(name, names, folder, cell=4, colors=32):
    img = load(name)
    mask = subject_mask(np.asarray(img))
    groups, n = ndimage.label(ndimage.binary_dilation(mask, iterations=18))
    boxes = ndimage.find_objects(groups)
    boxes = [b for b in boxes if (b[0].stop - b[0].start) * (b[1].stop - b[1].start) > 2500]
    rows = sorted(boxes, key=lambda b: b[0].start)
    ordered, line = [], []
    for b in rows:  # group boxes into rows, then sort each row left to right
        if line and b[0].start > line[0][0].stop - 20:
            ordered += sorted(line, key=lambda x: x[1].start)
            line = []
        line.append(b)
    ordered += sorted(line, key=lambda x: x[1].start)
    paths = []
    for label, (ys, xs) in zip(names, ordered):
        crop = img.crop((xs.start, ys.start, xs.stop, ys.stop))
        paths.append(save(trim(pixelate(crop, cell, colors, mask[ys, xs])), f"{folder}/{label}.webp"))
    return paths


# Role: skyline layer at dusk and at night; lit windows are found before palette reduction merges them away
# Input: source name, art-pixel size
# Output: list of lit-window pixel coordinates (also writes both skyline images)
def skylines(name, cell=2, colors=56):
    img = load(name)
    mask = subject_mask(np.asarray(img))
    full = pixelate(img, cell, colors, mask)
    l, t, rr, bb = full.getchannel("A").getbbox()
    dusk = full.crop((l, t, rr, bb))
    small = np.asarray(img.resize(full.size, Image.Resampling.BOX)).astype(int)[t:bb, l:rr]
    r, g, b = small[..., 0], small[..., 1], small[..., 2]
    arr = np.asarray(dusk).astype(float)
    lit = (r > 175) & (g > 125) & (b < 110) & (r - b > 90) & (arr[..., 3] > 0)
    rgb, a = arr[..., :3], arr[..., 3]
    # A regular grid of window positions inside each facade (seeded, so rebuilds are identical).
    inside = ndimage.binary_erosion(a > 0, iterations=2)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    grid = inside & (xx % 3 == 1) & (yy % 4 == 2) & (yy < a.shape[0] - 6)
    roll = np.random.default_rng(7).random(a.shape)
    day = rgb.copy()
    day[lit | (grid & (roll < 0.10))] = [249, 190, 50]
    night = rgb * np.array([0.34, 0.40, 0.58]) + np.array([4, 10, 26])
    night[lit | (grid & (roll < 0.30))] = [249, 190, 50]
    save(Image.fromarray(np.dstack([day, a]).astype(np.uint8), "RGBA"), "environment/skyline-dusk.webp")
    save(Image.fromarray(np.dstack([np.clip(night, 0, 255), a]).astype(np.uint8), "RGBA"), "environment/skyline-night.webp")
    ys, xs = np.nonzero(grid & (roll >= 0.10) & (roll < 0.22))  # unlit at dusk: these switch on and off in the browser
    return dusk.size, list(zip(xs.tolist(), ys.tolist()))


def group_portrait(paths, rel, gap=6):
    sprites = [Image.open(p) for p in paths]
    h = max(s.height for s in sprites)
    w = sum(s.width for s in sprites) + gap * (len(sprites) - 1)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    for s in sprites:
        canvas.alpha_composite(s, (x, h - s.height))
        x += s.width + gap
    return save(canvas, rel)


def build():
    team = [sprite(f"char-{k}", f"characters/{k}.webp") for k in ("statistician", "spatial", "time", "weather")]
    group_portrait(team, "characters/team.webp")

    for name, rel in [("hero-sky", "backgrounds/sky-sunset.webp"), ("scene-office", "backgrounds/office.webp"),
                      ("scene-street", "backgrounds/street.webp"), ("scene-board", "backgrounds/board-room.webp"),
                      ("scene-time", "backgrounds/time-desk.webp"), ("scene-weather", "backgrounds/weather-roof.webp"),
                      ("scene-hq", "backgrounds/headquarters.webp")]:
        scene(name, rel)
    cork("backgrounds/cork.webp")

    (w, h), windows = skylines("hero-skyline")
    (OUT / "environment" / "skyline-windows.json").write_text(json.dumps({"w": w, "h": h, "lit": windows}))
    print(f"skyline: {len(windows)} lit window pixels")
    sprite("hero-tracks", "environment/el-tracks.webp", cell=2, colors=40)
    sprite("train", "environment/el-train.webp", cell=2, colors=32)
    sprite("barricade", "objects/barricade.webp", cell=4, colors=24)

    sheet("props", ["pin-red", "magnifier", "folder", "note", "photo", "map", "mug", "pin-gold"], "objects")
    sheet("weather-props", ["cloud-big", "cloud-long", "cloud-puff", "sun", "cloud-rain", "umbrella"], "environment")

    for p in sorted(OUT.rglob("*.webp")):
        im = Image.open(p)
        print(f"{p.relative_to(OUT)}  {im.width}×{im.height}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    build()
