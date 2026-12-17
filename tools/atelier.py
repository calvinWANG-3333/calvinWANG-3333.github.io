# Prepares photographs and drawings for the Atelier section.
#
# 1. put the originals in atelier_raw/photo/ and atelier_raw/drawing/
#    (that folder is ignored by git, so the full-size files never get published)
# 2. run:  python3 tools/atelier.py
# 3. paste the printed lines into `atelier.works` in assets/js/content.js
#
# The file name becomes the description: seine-at-dusk.jpg -> "Seine at dusk".
# Files are listed in name order, so start names with 01-, 02-, ... to choose the order.

from pathlib import Path
from PIL import Image, ImageOps

try:
    import pillow_heif                      # optional: lets Pillow open iPhone .HEIC files
    pillow_heif.register_heif_opener()
except ImportError:
    pass

RAW = Path("atelier_raw")
OUT = Path("assets/img/atelier")
KINDS = {"photo": "Photograph", "drawing": "Drawing"}
LONG_EDGE = 2400                            # sharp on a retina screen, still light
QUALITY = 85
EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".heic"}


def describe(stem):
    # "03-seine_at-dusk" -> "Seine at dusk"
    words = stem.replace("_", " ").replace("-", " ").split()
    if words and words[0].isdigit():
        words = words[1:]
    text = " ".join(words)
    return text[:1].upper() + text[1:]


# 1. collect the originals
OUT.mkdir(parents=True, exist_ok=True)
lines = []
for kind, word in KINDS.items():
    files = sorted(p for p in (RAW / kind).glob("*") if p.suffix.lower() in EXTS)
    print(f"# {kind}: {len(files)} file(s)")

    # 2. resize, fix rotation, drop metadata (GPS included), save as JPEG
    for n, src in enumerate(files, start=1):
        im = Image.open(src)
        im = ImageOps.exif_transpose(im)    # phone photos are often stored sideways
        im = im.convert("RGB")              # also flattens PNG transparency
        im.thumbnail((LONG_EDGE, LONG_EDGE), Image.LANCZOS)

        name = f"{kind}-{n:02d}.jpg"
        im.save(OUT / name, "JPEG", quality=QUALITY, optimize=True, progressive=True)   # no exif= : nothing personal is kept

        # 3. the line for content.js
        alt = describe(src.stem) or f"{word} {n}"
        alt = alt.replace('"', "'")
        lines.append(
            f'      {{ src: "assets/img/atelier/{name}", w: {im.width}, h: {im.height}, kind: "{kind}", '
            f'alt: {{ en: "{alt}", fr: "{alt}" }} }},'
        )

print("\n// paste inside atelier.works in assets/js/content.js")
print("\n".join(lines))
