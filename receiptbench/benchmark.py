import os
from collections import Counter
from pathlib import Path

from .assets import ROOT
from .extract import decimal_value


def score(sample, prediction):
    expected = decimal_value(sample["total"])
    reason = prediction.status
    if prediction.value is not None:
        amount = decimal_value(prediction.value)
        if amount == expected:
            reason = "exact"
        elif "subtotal" in sample and amount == decimal_value(sample["subtotal"]):
            reason = "subtotal_selected"
        elif "tax" in sample and amount == decimal_value(sample["tax"]):
            reason = "tax_selected"
        else:
            reason = "wrong_amount"
    return dict(id=sample["id"], language=sample["language"], image=sample["image"],
                currency=sample["currency"], expected=str(expected), predicted=prediction.value,
                outcome=reason, evidence=prediction.evidence)


def summarize(results):
    summary = {}
    for group in ("en", "fa", "all"):
        rows = [r for r in results if group == "all" or r["language"] == group]
        counts = Counter(r["outcome"] for r in rows)
        correct = counts["exact"]
        summary[group] = dict(documents=len(rows), exact=correct,
                              predicted=sum(r["predicted"] is not None for r in rows),
                              exact_match=correct / len(rows), outcomes=dict(sorted(counts.items())))
    return summary


def markdown(report, output_dir):
    summary = report["summary"]
    lines = ["# ReceiptBench v1 results", "",
             "Exact numeric match of the final payable total in the document’s native currency. "
             "Every missing prediction counts as an error.", "",
             "| Cohort | Documents | Exact | With a prediction | Exact match |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for group, name in [("en", "English · real receipts"), ("fa", "Persian · synthetic invoices"), ("all", "Combined")]:
        r = summary[group]
        lines.append(f"| {name} | {r['documents']} | {r['exact']} | {r['predicted']} | {r['exact_match']:.1%} |")
    control = report["original_docflow"]
    lines.extend(["", f"Paired control on the {len(control)} unmodified DocFlow images: "
                  f"{sum(r['outcome'] == 'exact' for r in control)}/{len(control)} exact. "
                  "These images share the Persian cohort’s document IDs and are scored separately.",
                  "", "## Per-document results", "",
                  "Open an ID to inspect its image. The JSON report includes the normalized OCR line used as evidence.", "",
                  "| Image | Language | Currency | Reference | Prediction | Outcome |",
                  "| --- | --- | --- | ---: | ---: | --- |"])
    for r in report["results"]:
        value = r["predicted"] if r["predicted"] is not None else "—"
        target = Path(os.path.relpath(ROOT / r["image"], output_dir)).as_posix()
        lines.append(f"| [{r['id']}]({target}) | {r['language']} | {r['currency'] or '—'} | "
                     f"{r['expected']} | {value} | {r['outcome']} |")
    return "\n".join(lines) + "\n"
