import argparse
import os
import platform
import time
from math import ceil
from pathlib import Path

os.environ["OMP_THREAD_LIMIT"] = "1"

import PIL
import tesserocr
from PIL import Image, ImageOps

from .assets import ROOT, file_hash, json_text, read_samples
from .benchmark import markdown, score, summarize
from .extract import extract_total


def recognize(path, language):
    # A fresh engine per image makes predictions independent of document order.
    with tesserocr.PyTessBaseAPI(path=str(ROOT / "models"), lang=language,
                                oem=tesserocr.OEM.LSTM_ONLY, psm=tesserocr.PSM.SINGLE_BLOCK) as api:
        with Image.open(path) as image:
            api.SetImage(ImageOps.grayscale(image))
            api.SetSourceResolution(300)
            return api.GetUTF8Text()


def main():
    parser = argparse.ArgumentParser(description="Run image-only OCR and score all 40 ReceiptBench v1 inputs.")
    parser.add_argument("--out", type=Path, default=ROOT / ".cache/run")
    parser.add_argument("--check", action="store_true", help="compare predictions with the committed reference")
    parser.add_argument("--save-ocr", action="store_true", help="save full local OCR text for error analysis")
    args = parser.parse_args()
    if args.check and args.out.resolve() == (ROOT / "reference").resolve():
        parser.error("Use a separate output directory when checking the reference.")
    rows = read_samples()
    args.out.mkdir(parents=True, exist_ok=True)
    def predict(sample, text_dir):
        start = time.perf_counter()
        text = recognize(ROOT / sample["image"], {"en": "eng", "fa": "fas+eng"}[sample["language"]])
        prediction = extract_total(text)
        elapsed = (time.perf_counter() - start) * 1000
        if args.save_ocr:
            dest = args.out / text_dir
            dest.mkdir(exist_ok=True)
            (dest / (sample["id"] + ".txt")).write_text(text, encoding="utf-8")
        return score(sample, prediction), elapsed

    results, times, controls = [], [], []
    for sample in rows:
        result, elapsed = predict(sample, "ocr")
        results.append(result)
        times.append(elapsed)
        if sample["language"] == "fa":
            control, _ = predict({**sample, "image": sample["original_image"]}, "ocr-original")
            controls.append(control)
    report = dict(benchmark="ReceiptBench/v1", baseline="tesseract-total-rules/v1",
                  manifest_sha256=file_hash(ROOT / "data/manifest.json"),
                  summary=summarize(results), results=results, original_docflow=controls)
    actual = json_text(report)
    (args.out / "results.json").write_text(actual, encoding="utf-8", newline="\n")
    (args.out / "RESULTS.md").write_text(markdown(report, args.out), encoding="utf-8", newline="\n")
    timing = dict(python=platform.python_version(), platform=platform.platform(), pillow=PIL.__version__,
                  tesserocr=tesserocr.__version__, engine=tesserocr.tesseract_version(),
                  per_image_ms=[round(t, 2) for t in times],
                  p95_ms=round(sorted(times)[ceil(0.95 * len(times)) - 1], 2))
    (args.out / "environment.json").write_text(json_text(timing), encoding="utf-8", newline="\n")
    for cohort, stats in report["summary"].items():
        print(f"{cohort}: {stats['exact']}/{stats['documents']} exact ({stats['exact_match']:.1%})")
    if args.check:
        reference = (ROOT / "reference/results.json").read_text(encoding="utf-8")
        if reference != actual:
            raise SystemExit(f"Reference differs. Inspect {args.out / 'results.json'}")
        print("All 40 benchmark records and 20 paired control predictions match the reference.")


if __name__ == "__main__":
    main()
