"""Load a document file and decide how the model should read it.

Digital PDFs carry a text layer: sending that text is cheaper and more exact than
an image. Scans, photos and image-only PDFs have none, so their pages are sent as
images to a vision model.
"""
from __future__ import annotations

import io
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf
from PIL import Image as PILImage
from PIL import ImageOps

from .providers import Image

MAX_SIDE = 1600  # px; enough for 8-9 pt print, keeps image tokens bounded
MIN_TEXT_CHARS = 80  # below this a PDF "text layer" is noise (page numbers, stamps)
MAX_PAGES = 4
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}
SUPPORTED_SUFFIXES = IMAGE_SUFFIXES | {".pdf"}


@dataclass
class Prepared:
    route: str  # "text-layer" or "vision"
    text: str = ""
    images: list[Image] = field(default_factory=list)


def _encode(img: PILImage.Image) -> Image:
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE), PILImage.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    return Image(buf.getvalue(), "image/jpeg")


def pdf_text(data: bytes) -> str:
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        return "\n\n".join(page.get_text("text") for page in list(pdf)[:MAX_PAGES]).strip()


def prepare_bytes(data: bytes, suffix: str) -> Prepared:
    suffix = suffix.lower()
    if suffix == ".pdf":
        text = pdf_text(data)
        if len(text) >= MIN_TEXT_CHARS:
            return Prepared("text-layer", text=text)
        images = []
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            for page in list(pdf)[:MAX_PAGES]:
                pix = page.get_pixmap(dpi=200)
                images.append(_encode(PILImage.frombytes("RGB", (pix.width, pix.height), pix.samples)))
        return Prepared("vision", images=images)
    if suffix in IMAGE_SUFFIXES:
        return Prepared("vision", images=[_encode(PILImage.open(io.BytesIO(data)))])
    raise ValueError(f"unsupported file type {suffix}")


def prepare(path: Path) -> Prepared:
    return prepare_bytes(path.read_bytes(), path.suffix)


def preview_png(path: Path, page: int = 0) -> bytes:
    """First page as PNG for the review screen."""
    if path.suffix.lower() == ".pdf":
        with pymupdf.open(path) as pdf:
            return pdf[min(page, len(pdf) - 1)].get_pixmap(dpi=110).tobytes("png")
    img = ImageOps.exif_transpose(PILImage.open(path)).convert("RGB")
    img.thumbnail((1400, 1400))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()
