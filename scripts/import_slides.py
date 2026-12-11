"""Refresh the offline slides after you edit the deck.

  1. In the deck, download it as a PDF.
  2. make slides PDF=~/Downloads/The_Prompt_Is_Not_a_Control.pdf

Each page becomes slides/NN_slide.webp at 1920x1080, which http://localhost:8000/slides shows.
Needs PyMuPDF once: .venv/bin/pip install pymupdf
"""
import shutil
import sys
from pathlib import Path

import _path  # noqa: F401
from bank import config

OUT = config.ROOT / "slides"


def main(pdf: Path):
    try:
        import pymupdf as fitz
    except ImportError:
        raise SystemExit("Install PyMuPDF first: .venv/bin/pip install pymupdf")
    doc = fitz.open(pdf)
    for old in [*OUT.glob("*.webp"), *OUT.glob("*.png")]:
        old.unlink()
    for n, page in enumerate(doc, 1):
        zoom = 1920 / page.rect.width
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        png = OUT / f"{n:02d}_slide.png"
        pix.save(png)
        try:
            from PIL import Image
            Image.open(png).save(png.with_suffix(".webp"), quality=92); png.unlink()
        except ImportError:  # no Pillow: keep PNGs, the viewer accepts them too
            pass
    shutil.copyfile(pdf, OUT / "The_Prompt_Is_Not_a_Control.pdf")
    print(f"{len(doc)} slides -> {OUT}. Reload http://localhost:8000/slides")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]).expanduser())
