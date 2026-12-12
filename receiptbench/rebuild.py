"""Optional audit: reconstruct the distributed inputs from pinned upstream files."""
import argparse
import hashlib
import json
import shutil
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pyarrow.parquet as pq

from .assets import DOCFLOW_REV, MODEL_SHA, ROOT, SROIE_REV, TESSDATA_REV, file_hash, json_text
from .render_fa import render_invoice

HF = "https://huggingface.co/datasets"
SROIE = f"{HF}/jsdnrs/ICDAR2019-SROIE/resolve/{SROIE_REV}"
DOCFLOW = f"{HF}/alirezaaminzadeh/docflow-invoice-samples-fa/resolve/{DOCFLOW_REV}"
MODELS = f"https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/{TESSDATA_REV}"


def fetch(url, dest, digest=None):
    if dest.exists() and digest and file_hash(dest) == digest:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        try:
            with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                path = Path(tmp.name)
                try:
                    with urllib.request.urlopen(url, timeout=100) as response:
                        shutil.copyfileobj(response, tmp)
                except Exception:
                    tmp.close()
                    path.unlink(missing_ok=True)
                    raise
            if digest and file_hash(path) != digest:
                path.unlink()
                raise ValueError(f"Checksum mismatch: {url}")
            path.replace(dest)
            return dest
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def select_ids(source, ids):
    def rank(doc_id):
        return hashlib.sha256(f"ReceiptBench/v1/{source}/{doc_id}".encode()).digest()
    return sorted(ids, key=lambda doc_id: (rank(doc_id), doc_id))[:20]


def make_row(out, lang, doc_id, ext, data, currency, total):
    image = f"data/{lang}/{doc_id}.{ext}"
    path = out / image
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return dict(id=doc_id, language=lang, image=image, currency=currency,
                total=str(total), sha256=hashlib.sha256(data).hexdigest())


def build(cache, out):
    shard = fetch(f"{SROIE}/data/train-00000-of-00001.parquet?download=true",
                  cache / "sroie.parquet", "b18c16b4d8481e5e4537a1700e4616907fe4acd92d6362a7e430b0e866213887")
    parquet = pq.ParquetFile(shard)
    ids = parquet.read(columns=["key"])["key"].to_pylist()
    if len(set(ids)) != 626:
        raise ValueError("Unexpected SROIE train IDs")
    chosen = set(select_ids("sroie", ids))
    rows = []
    for batch in parquet.iter_batches(columns=["key", "entities", "image"], batch_size=8):
        for doc in batch.to_pylist():
            if doc["key"] in chosen:
                rows.append(make_row(out, "en", doc["key"], "jpg", doc["image"]["bytes"],
                                     None, doc["entities"]["total"]))

    labels = fetch(f"{DOCFLOW}/annotations.json", cache / "annotations.json",
                   "c065698bf44ef3f55bed52beb5013695fe369323d539c099fbac89166879c6b8")
    fa = {d["id"]: d for d in json.loads(labels.read_text(encoding="utf-8"))
          if d["language"] == "fa" and d["synthetic"] is True}
    if len(fa) != 40:
        raise ValueError("Unexpected DocFlow Persian pool")

    def build_fa(doc_id):
        doc = fa[doc_id]
        source = doc["image"]
        path = fetch(f"{DOCFLOW}/{source}", cache / source)
        original = f"data/fa-original/{doc_id}.png"
        (out / original).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, out / original)
        row = make_row(out, "fa", doc_id, "png", render_invoice(doc), doc["currency"], doc["total_amount"])
        row.update(original_image=original, original_sha256=file_hash(path))
        row.update(subtotal=str(doc["subtotal"]), tax=str(doc["tax_amount"]))
        return row

    with ThreadPoolExecutor(max_workers=4) as pool:
        rows.extend(pool.map(build_fa, select_ids("docflow", fa)))
    rows.sort(key=lambda r: (r["language"], r["id"]))
    if len(rows) != 40:
        raise ValueError("Incomplete subset")
    (out / "data/manifest.json").write_text(json_text(rows), encoding="utf-8", newline="\n")
    for lang, digest in MODEL_SHA.items():
        fetch(f"{MODELS}/{lang}.traineddata", out / "models" / f"{lang}.traineddata", digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / ".cache/upstream")
    parser.add_argument("--out", type=Path, default=ROOT / ".cache/rebuilt")
    args = parser.parse_args()
    build(args.cache, args.out)
    print(f"Rebuilt 40 inputs and two language models in {args.out}")
