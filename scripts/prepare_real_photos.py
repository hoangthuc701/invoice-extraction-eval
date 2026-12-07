"""Add the `real_photo` split: real invoices and receipts photographed with a phone.

Source: Cruz & Castelli, "Dataset of invoices and receipts including annotation of
relevant fields", Zenodo 10.5281/zenodo.6371710 (CC BY 4.0): 813 photos of a Portuguese
company's purchase invoices and receipts, with human annotations of 8 fields. The images
are also mirrored on Hugging Face (Francisco-Cruz/InvoicesReceiptsPT, 1_Images/).

Only the fields the annotators labelled are scored (`scored_fields` in each label):
no line items, no IBAN, no client name, no total net, and no seller (see SCORED).
Annotations are lowercased and dates are ISO; the printed dates are day-first
(`date_order: dmy`). `country: PT` turns on the Portuguese validation rules.

Input : --ann-dir  folder with the unzipped 2_Annotations_Json/*.txt from the Zenodo record
Output: data/docs/real-NNN.jpg, data/labels/real-NNN.json, data/splits.json["real_photo"]
Images are cached in data/raw/real_photo/ (git-ignored).

Usage: python scripts/prepare_real_photos.py --ann-dir path/to/2_Annotations_Json [--n 20] [--seed 7]
       [--split real_photo_fresh --prefix fresh]   a further set, never sharing a photo with
                                                   the splits already built
"""
from __future__ import annotations

import argparse
import json
import random
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "real_photo"
IMAGE_URL = "https://huggingface.co/datasets/Francisco-Cruz/InvoicesReceiptsPT/resolve/main/1_Images/{name}.jpg"
SOURCE = "Cruz & Castelli, Zenodo 10.5281/zenodo.6371710 (CC BY 4.0)"
STORE_LONG_SIDE = 2000  # phone photos are ~4000 px; 2000 keeps small print readable
# seller is not scored: annotators wrote the brand plus head-office address (pingo doce r actor),
# the receipt prints the legal name and shop details, so the comparison would measure the
# labelling convention, not the reading.
SCORED = ["invoice_no", "invoice_date", "seller_tax_id", "client_tax_id", "total_vat", "total_gross"]


def blank(value: str | None) -> str | None:
    return value.strip() if value and value.strip() else None


def to_label(ann: dict) -> dict:
    seller = " ".join(p for p in (blank(ann.get("company")), blank(ann.get("address"))) if p) or None
    return {
        "header": {
            "invoice_no": blank(ann.get("invoice_number")),
            "invoice_date": blank(ann.get("date")),
            "seller": seller,
            "client": None,
            "seller_tax_id": blank(ann.get("nif_seller")),
            "client_tax_id": blank(ann.get("nif_buyer")),
            "iban": None,
        },
        "items": None,  # not annotated: line items are not scored for this split
        "totals": {"total_net": None, "total_vat": blank(ann.get("iva_amount")),
                   "total_gross": blank(ann.get("total"))},
    }


def fetch(name: str) -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / f"{name}.jpg"
    if not path.exists():
        urllib.request.urlretrieve(IMAGE_URL.format(name=name), path)
    return path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ann-dir", type=Path, required=True)
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--split", default="real_photo")
    ap.add_argument("--prefix", default="real", help="doc id prefix, one per split")
    args = ap.parse_args()
    docs_dir, labels_dir = ROOT / "data" / "docs", ROOT / "data" / "labels"
    # photos already used by another real split stay out, so a new split is truly unseen
    used = {json.loads(p.read_text("utf-8"))["source"].rsplit(" ", 1)[-1].removesuffix(".jpg")
            for p in labels_dir.glob("*.json") if not p.name.startswith(f"{args.prefix}-")}

    anns = {}
    for p in sorted(args.ann_dir.glob("*.txt")):
        ann = json.loads(p.read_text("utf-8"))
        # an invoice with no number, date or total is not a usable test case
        if p.stem not in used and blank(ann.get("invoice_number")) and blank(ann.get("date")) and blank(ann.get("total")):
            anns[p.stem] = ann
    picked = random.Random(args.seed).sample(sorted(anns), args.n)

    for old in list(docs_dir.glob(f"{args.prefix}-*")) + list(labels_dir.glob(f"{args.prefix}-*")):
        old.unlink()
    ids = []
    for n, name in enumerate(picked, start=1):
        doc_id = f"{args.prefix}-{n:03d}"
        img = ImageOps.exif_transpose(Image.open(fetch(name))).convert("RGB")
        img.thumbnail((STORE_LONG_SIDE, STORE_LONG_SIDE), Image.LANCZOS)
        img.save(docs_dir / f"{doc_id}.jpg", quality=88)
        label = {"doc_id": doc_id, "split": args.split, "file": f"{doc_id}.jpg",
                 "source": f"{SOURCE} {name}.jpg", "kind": "real_photo", "degradations": [],
                 "country": "PT", "date_order": "dmy", "scored_fields": SCORED, **to_label(anns[name])}
        label["label_fixes"] = []  # labels kept exactly as annotated; disagreements are checked in the report
        (labels_dir / f"{doc_id}.json").write_text(json.dumps(label, indent=2, ensure_ascii=False), "utf-8")
        ids.append(doc_id)

    splits_path = ROOT / "data" / "splits.json"
    splits = json.loads(splits_path.read_text("utf-8"))
    splits[args.split] = ids
    splits_path.write_text(json.dumps(splits, indent=2), "utf-8")
    print(f"{args.split}={len(ids)} from a pool of {len(anns)} annotated photos")


if __name__ == "__main__":
    main()
