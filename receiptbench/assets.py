import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SROIE_REV = "bffe40c26759f3376ec2b3ae9031dbba54cd587c"
DOCFLOW_REV = "b9c7f78773612536a982c3fb76c45c08c29dbb5c"
TESSDATA_REV = "87416418657359cb625c412a48b6e1d6d41c29bd"
MODEL_SHA = {
    "eng": "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
    "fas": "db1c0a91208aff00d3cf1ed2c1d23f76419afd5f024688b4f71adc3f2ce4a505",
}


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def read_samples():
    rows = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))
    counts = {lang: sum(r["language"] == lang for r in rows) for lang in ("en", "fa")}
    if len(rows) != 40 or len({r["id"] for r in rows}) != 40 or counts != {"en": 20, "fa": 20}:
        raise ValueError(f"Expected 20 distinct samples per cohort, found {counts}")
    for row in rows:
        if file_hash(ROOT / row["image"]) != row["sha256"]:
            raise ValueError(f"Image checksum mismatch: {row['image']}")
        if row["language"] == "fa" and file_hash(ROOT / row["original_image"]) != row["original_sha256"]:
            raise ValueError(f"DocFlow control image checksum mismatch: {row['id']}")
    for lang, digest in MODEL_SHA.items():
        if file_hash(ROOT / "models" / f"{lang}.traineddata") != digest:
            raise ValueError(f"OCR weights checksum mismatch for {lang}")
    return rows
