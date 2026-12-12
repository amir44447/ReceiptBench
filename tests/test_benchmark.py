import unittest

from receiptbench.assets import read_samples
from receiptbench.benchmark import score, summarize
from receiptbench.extract import Prediction, decimal_value, extract_total


class ExtractionTests(unittest.TestCase):
    def test_prefers_final_amount_to_subtotal_cash_or_change(self):
        prediction = extract_total("Sub-total 12.30\nGrand Total 13.00\nCash 20.00\nChange Due 7.00")
        self.assertEqual(prediction.value, "13.00")

    def test_ignores_quantity_and_tax(self):
        self.assertIsNone(extract_total("Total Qty 2\nTotal Tax 0.63").value)

    def test_rtl_amount_before_label_and_unicode_digits(self):
        self.assertEqual(extract_total("۱۲۳٬۴۵۶ ریال   مبلغ کل").value, "123456")
        self.assertEqual(decimal_value("١٢٫٥٠"), decimal_value("12.5"))

    def test_amount_only_next_line(self):
        self.assertEqual(extract_total("TOTAL\nRM 1,004.90").value, "1004.90")

    def test_missing_amount_does_not_consume_a_different_field(self):
        prediction = extract_total("TOTAL\nCASH 100.00")
        self.assertEqual(prediction.status, "amount_unreadable")
        self.assertIsNone(prediction.value)

    def test_malformed_grouping_is_rejected(self):
        with self.assertRaises(ValueError):
            decimal_value("3,20,45")
        self.assertIsNone(extract_total("Grand total 3,20,45").value)

    def test_scoring_uses_exact_decimal_and_preserves_abstentions(self):
        sample = dict(id="fixture", language="en", image="fixture.jpg", currency=None, total="$8.20")
        correct = score(sample, extract_total("total 8.2"))
        missing = score({**sample, "language": "fa"}, extract_total("cash 20"))
        self.assertEqual(correct["outcome"], "exact")
        self.assertEqual(missing["outcome"], "no_total_label")
        self.assertEqual(summarize([correct, missing])["all"]["exact_match"], 0.5)

    def test_subtotal_diagnostic_is_assigned_only_during_scoring(self):
        sample = dict(id="fixture", language="fa", image="fixture.png", currency="IRR",
                      total="109", subtotal="100", tax="9")
        self.assertEqual(score(sample, Prediction("100", "extracted", "total 100"))["outcome"],
                         "subtotal_selected")


class DatasetTests(unittest.TestCase):
    def test_frozen_inputs(self):
        rows = read_samples()
        self.assertEqual(len({r["sha256"] for r in rows}), 40)
        for r in rows:
            self.assertGreaterEqual(decimal_value(r["total"]), 0)
            if r["language"] == "fa":
                self.assertEqual(r["currency"], "IRR")
                self.assertEqual(decimal_value(r["total"]),
                                 decimal_value(r["subtotal"]) + decimal_value(r["tax"]))


if __name__ == "__main__":
    unittest.main()
