# ReceiptBench

A CPU benchmark for reading the **final payable amount** from a document image. It covers 40 document identities: 20 scanned English receipts from SROIE train and 20 synthetic Persian invoices derived from DocFlow. The images, reference totals, checksums and OCR weights are included. [راهنمای فارسی](README.fa.md)

| Input to the OCR engine | Exact total | Accuracy |
| --- | ---: | ---: |
| English receipt scans | 11 / 20 | 55% |
| Persian invoices with Persian labels and digits | 14 / 20 | 70% |
| **Main benchmark** | **25 / 40** | **62.5%** |
| Paired control: original render of the same 20 DocFlow records | 20 / 20 | 100% |

The original DocFlow images use English “Grand Total” labels and Latin digits in the amount field. The Persian render uses the same invoice fields, amount and currency, with a right-to-left layout, Persian labels and Persian digits. The control lets you see what changes when the same records are rendered differently. One template is used for the Persian render. These are development results on synthetic Persian documents. The design changes several visual properties together.

[Open all 40 images and their scores](reference/RESULTS.md) · [Inspect predictions, control scores and OCR evidence](reference/results.json) · [Data and licenses](ATTRIBUTION.md)

## Reproduce the results

Use CPython **3.11** in a virtual environment. From the repository root, create and activate it:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```sh
python3.11 -m venv .venv
. .venv/bin/activate
```

Then run:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m receiptbench --check
```

The benchmark runs offline after installing the two pinned wheels. The Windows x64 reference uses Tesseract 5.5.4 through tesserocr. GitHub Actions uses Windows x64 for the full check on pushes, pull requests and manual runs. The check compares all predicted amounts, outcomes and evidence lines against the committed JSON and exits with a failure if they differ. Other platforms use their native wheels and can also generate a report with `python -m receiptbench`.

The local run writes `.cache/run/results.json`, `RESULTS.md` and `environment.json`. Use `--save-ocr` for full OCR transcripts. Timing is recorded separately as one measurement per main image, including a fresh engine, image decoding, OCR and the amount rule. The p95 is the nearest-rank value and depends on the machine. [Reference environment](reference/environment.json)

## What is measured

- **Selection.** Within each source, IDs are ranked by SHA-256 of `ReceiptBench/v1/{source}/{id}` encoded as UTF-8. We take the first 20 from the 626 SROIE training IDs and the first 20 from the 40 DocFlow records marked `language=fa` and `synthetic=true`. The ranking uses IDs alone. The manifest contains the original total string and SHA-256 of each image. [Manifest](data/manifest.json)
- **Inference.** Tesseract receives the grayscale image and the known language (`eng` or `fas+eng`), using its LSTM engine and single-block segmentation. The extraction rule looks for payable-total labels and a nearby monetary amount. It can abstain. Reference amounts and source transcriptions are excluded from inference. [Image inference](receiptbench/__main__.py) · [Extraction rules](receiptbench/extract.py)
- **Scoring.** Compare numeric totals with exact decimal arithmetic in the printed unit. Normalize digit scripts, grouping marks and an optional currency prefix. Count every abstention in the denominator. The task scores the amount only. DocFlow supplies IRR, while SROIE has no separate currency field. The 20 control images never enter the 40-document denominator.
- **Errors.** On receipt `X51005757346`, the rule chose the tax of 1.48 instead of the total of 26.10. On Persian invoice `inv_003`, the OCR text identified the amount line but read the last digit as ۳ instead of ۲. The JSON retains the normalized evidence that led to each prediction. [English example](data/en/X51005757346.jpg) · [Persian example](data/fa/inv_003.png) · [Same invoice in DocFlow](data/fa-original/inv_003.png)

## Rebuild the inputs from upstream

This optional audit downloads the pinned SROIE train shard (319 MB), the DocFlow annotations and selected original PNGs, and the two OCR weight files. It writes into a separate directory and leaves the distributed benchmark available for comparison. The renderer uses the included Vazirmatn font.

```sh
python -m pip install -r requirements-rebuild.txt
python -m receiptbench.rebuild
git diff --no-index --exit-code -- data .cache/rebuilt/data
git diff --no-index --exit-code -- models .cache/rebuilt/models
```

The source revisions and source-file digests are recorded in the [builder](receiptbench/rebuild.py) and [asset definitions](receiptbench/assets.py). The Persian renderer is included so the changes to the original invoices can be inspected. Exact PNG reconstruction was checked on the Windows reference environment. [Renderer](receiptbench/render_fa.py)
