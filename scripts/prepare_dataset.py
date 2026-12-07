"""Build the labelled evaluation set from the public katanaml invoices dataset.

Input : data/raw/{test,validation}.parquet  (https://huggingface.co/datasets/katanaml-org/invoices-donut-data-v1, MIT)
Output: data/docs/<id>.(png|jpg|pdf), data/labels/<id>.json, data/splits.json

Deterministic: the same seed always yields the same documents, split and degradations.
The source scans are clean, so ~40% of documents get synthetic degradation
(rotation, blur, low resolution, JPEG artefacts, uneven lighting) to stand in for
phone photos and bad scans. Each label records exactly what was applied.

Usage: python scripts/prepare_dataset.py [--dev 30] [--test 20] [--seed 7]
"""
from __future__ import annotations

import argparse
import io
import json
import random
import sys
from pathlib import Path

import pymupdf as fitz
import pyarrow.parquet as pq
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
STORE_WIDTH = 1654  # ~200 dpi for A4; plenty for reading, keeps the repo small
DEGRADED_SHARE = 0.4
PDF_PER_SPLIT = {"dev": 3, "test": 2}


def load_rows() -> list[dict]:
    """All rows with a well-formed label, tagged with where they came from."""
    rows = []
    for split in ("test", "validation"):
        for i, row in enumerate(pq.read_table(RAW / f"{split}.parquet").to_pylist()):
            gt = json.loads(row["ground_truth"]).get("gt_parse", {})
            if not {"header", "items", "summary"} <= set(gt):
                print(f"skip {split}#{i}: malformed label", file=sys.stderr)
                continue
            rows.append({"source": f"{split}#{i}", "image": row["image"]["bytes"], "gt": gt})
    return rows


def to_label(gt: dict) -> dict:
    h, s = gt["header"], gt["summary"]
    return {
        "header": {k: h.get(k) for k in
                   ["invoice_no", "invoice_date", "seller", "client", "seller_tax_id", "client_tax_id", "iban"]},
        "items": [
            {
                "description": it.get("item_desc"),
                "qty": it.get("item_qty"),
                "net_price": it.get("item_net_price"),
                "net_worth": it.get("item_net_worth"),
                "vat_rate": it.get("item_vat"),
                "gross_worth": it.get("item_gross_worth"),
            }
            for it in gt["items"]
        ],
        "totals": {
            "total_net": s.get("total_net_worth"),
            "total_vat": s.get("total_vat"),
            "total_gross": s.get("total_gross_worth"),
        },
    }


def apply_fixes(label: dict, fixes: dict[str, str]) -> list[str]:
    """Apply hand-checked corrections; return the paths changed."""
    for path, value in fixes.items():
        section, *rest = path.split(".")
        if section == "items":
            label["items"][int(rest[0])][rest[1]] = value
        else:
            label[section][rest[0]] = value
    return sorted(fixes)


def degrade(img: Image.Image, rng: random.Random) -> tuple[Image.Image, list[str]]:
    """Apply 2-4 random distortions; return the image and a log of what was done."""
    ops = rng.sample(["rotate", "blur", "lowres", "lighting", "noise"], k=rng.randint(2, 4))
    applied = []
    img = img.convert("RGB")
    for op in ops:
        if op == "rotate":
            angle = round(rng.uniform(1.0, 4.0) * rng.choice([-1, 1]), 1)
            img = img.rotate(angle, expand=True, fillcolor=(235, 232, 225), resample=Image.BICUBIC)
            applied.append(f"rotate {angle} deg")
        elif op == "blur":
            r = round(rng.uniform(0.8, 1.6), 1)
            img = img.filter(ImageFilter.GaussianBlur(r))
            applied.append(f"blur r={r}")
        elif op == "lowres":
            f = round(rng.uniform(0.35, 0.5), 2)
            w, h = img.size
            img = img.resize((int(w * f), int(h * f)), Image.BILINEAR).resize((w, h), Image.BILINEAR)
            applied.append(f"downscale x{f}")
        elif op == "lighting":
            # Darken one side, like a phone shadow across the page.
            w, h = img.size
            grad = Image.linear_gradient("L").rotate(rng.choice([0, 90, 180, 270])).resize((w, h))
            dark = ImageEnhance.Brightness(img).enhance(rng.uniform(0.55, 0.7))
            img = Image.composite(img, dark, grad)
            applied.append("uneven lighting")
        elif op == "noise":
            w, h = img.size
            noise = Image.effect_noise((w, h), rng.uniform(25, 45)).convert("RGB")
            img = Image.blend(img, noise, 0.12)
            applied.append("sensor noise")
    return img, applied


def degrade_hard(img: Image.Image, rng: random.Random) -> tuple[Image.Image, list[str]]:
    """A bad phone photo: every distortion at once, stronger than degrade().

    Page shot at an angle on a table (keystone + rotation), out of focus, low resolution,
    a hand shadow across the page, sensor noise and heavy JPEG compression.
    """
    img = img.convert("RGB")
    w, h = img.size
    applied = []
    # Keystone: pad with a table-coloured border, then sample a jittered quad back to a rectangle.
    pad = int(w * 0.06)
    canvas = Image.new("RGB", (w + 2 * pad, h + 2 * pad), (120, 105, 90))
    canvas.paste(img, (pad, pad))
    cw, ch = canvas.size
    j = lambda: rng.uniform(0, pad * 1.6)  # noqa: E731
    top_squeeze = rng.uniform(0.02, 0.06) * cw  # far edge of the page looks narrower
    quad = (j() + top_squeeze, j(), j(), ch - j(), cw - j(), ch - j(), cw - j() - top_squeeze, j())
    img = canvas.transform((w, h), Image.QUAD, quad, resample=Image.BICUBIC)
    applied.append(f"perspective (top squeeze {top_squeeze / cw:.0%})")
    angle = round(rng.uniform(3.0, 7.0) * rng.choice([-1, 1]), 1)
    img = img.rotate(angle, expand=True, fillcolor=(120, 105, 90), resample=Image.BICUBIC)
    applied.append(f"rotate {angle} deg")
    f = round(rng.uniform(0.28, 0.34), 2)
    w, h = img.size
    img = img.resize((int(w * f), int(h * f)), Image.BILINEAR).resize((w, h), Image.BILINEAR)
    applied.append(f"downscale x{f}")
    r = round(rng.uniform(1.6, 2.2), 1)
    img = img.filter(ImageFilter.GaussianBlur(r))
    applied.append(f"blur r={r}")
    grad = Image.linear_gradient("L").rotate(rng.choice([0, 90, 180, 270])).resize((w, h))
    dark = ImageEnhance.Brightness(img).enhance(rng.uniform(0.35, 0.5))
    img = Image.composite(img, dark, grad)
    applied.append("strong shadow")
    noise = Image.effect_noise((w, h), rng.uniform(40, 60)).convert("RGB")
    img = Image.blend(img, noise, 0.15)
    applied.append("sensor noise")
    applied.append("jpeg q=30")
    return img, applied


def save_doc(img: Image.Image, doc_id: str, fmt: str, out: Path) -> str:
    if fmt == "pdf":
        buf = io.BytesIO()
        img.convert("RGB").save(buf, "JPEG", quality=80)
        pdf = fitz.open()
        page = pdf.new_page(width=595, height=842)  # A4 in points, image only, no text layer
        page.insert_image(page.rect, stream=buf.getvalue())
        name = f"{doc_id}.pdf"
        pdf.save(out / name)
    elif fmt in ("jpg", "jpg-hard"):
        name = f"{doc_id}.jpg"
        img.convert("RGB").save(out / name, "JPEG", quality=30 if fmt == "jpg-hard" else 55)
    else:
        name = f"{doc_id}.png"
        img.convert("L").save(out / name, optimize=True)
    return name


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", type=int, default=30)
    ap.add_argument("--test", type=int, default=20)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    fixes = json.loads((Path(__file__).parent / "label_fixes.json").read_text("utf-8"))
    rows = load_rows()
    rng.shuffle(rows)
    need = args.dev + args.test
    if len(rows) < need:
        sys.exit(f"only {len(rows)} usable rows, need {need}")

    docs_dir, labels_dir = ROOT / "data" / "docs", ROOT / "data" / "labels"
    for d in (docs_dir, labels_dir):
        d.mkdir(parents=True, exist_ok=True)
        for old in d.iterdir():
            if old.name.startswith(("dev-", "test-", "devhard-")):  # leave other scripts' splits alone
                old.unlink()

    splits: dict[str, list[str]] = {"dev": [], "test": []}
    plan = [("dev", r) for r in rows[: args.dev]] + [("test", r) for r in rows[args.dev:need]]
    for split in ("dev", "test"):
        members = [i for i, (s, _) in enumerate(plan) if s == split]
        degraded = set(rng.sample(members, round(len(members) * DEGRADED_SHARE)))
        as_pdf = set(rng.sample(members, PDF_PER_SPLIT[split]))
        for i in members:
            row = plan[i][1]
            doc_id = f"{split}-{len(splits[split]) + 1:03d}"
            img = Image.open(io.BytesIO(row["image"]))
            img = img.resize((STORE_WIDTH, round(img.height * STORE_WIDTH / img.width)), Image.LANCZOS)
            applied: list[str] = []
            if i in degraded:
                img, applied = degrade(img, rng)
            fmt = "pdf" if i in as_pdf else ("jpg" if applied else "png")
            file_name = save_doc(img, doc_id, fmt, docs_dir)
            label = {
                "doc_id": doc_id,
                "split": split,
                "file": file_name,
                "source": f"katanaml-org/invoices-donut-data-v1 {row['source']}",
                "kind": "degraded" if applied else "clean",
                "degradations": applied,
                **to_label(row["gt"]),
            }
            label["label_fixes"] = apply_fixes(label, fixes.get(row["source"], {}))
            (labels_dir / f"{doc_id}.json").write_text(json.dumps(label, indent=2, ensure_ascii=False), "utf-8")
            splits[split].append(doc_id)

    # dev_hard: the same dev invoices (same corrected labels), rendered from the clean
    # original as bad phone photos. Own RNG so dev/test above never change.
    hard_rng = random.Random(args.seed + 1000)
    splits["dev_hard"] = []
    for n, (_, row) in enumerate(plan[: args.dev], start=1):
        dev_label = json.loads((labels_dir / f"dev-{n:03d}.json").read_text("utf-8"))
        doc_id = f"devhard-{n:03d}"
        img = Image.open(io.BytesIO(row["image"]))
        img = img.resize((STORE_WIDTH, round(img.height * STORE_WIDTH / img.width)), Image.LANCZOS)
        img, applied = degrade_hard(img, hard_rng)
        label = {**dev_label, "doc_id": doc_id, "split": "dev_hard", "kind": "hard", "degradations": applied,
                 "file": save_doc(img, doc_id, "jpg-hard", docs_dir)}
        (labels_dir / f"{doc_id}.json").write_text(json.dumps(label, indent=2, ensure_ascii=False), "utf-8")
        splits["dev_hard"].append(doc_id)

    # keep splits built by other scripts (e.g. real_photo from prepare_real_photos.py)
    splits_path = ROOT / "data" / "splits.json"
    if splits_path.exists():
        splits = {**json.loads(splits_path.read_text("utf-8")), **splits}
    splits_path.write_text(json.dumps(splits, indent=2), "utf-8")
    n_deg = sum(1 for p in labels_dir.glob("*.json") if json.loads(p.read_text("utf-8"))["kind"] == "degraded")
    print(f"dev={len(splits['dev'])} test={len(splits['test'])} degraded={n_deg} usable_pool={len(rows)}")


if __name__ == "__main__":
    main()
