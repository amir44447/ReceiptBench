# ReceiptBench v1 results

Exact numeric match of the final payable total in the document’s native currency. Every missing prediction counts as an error.

| Cohort | Documents | Exact | With a prediction | Exact match |
| --- | ---: | ---: | ---: | ---: |
| English · real receipts | 20 | 11 | 19 | 55.0% |
| Persian · synthetic invoices | 20 | 14 | 19 | 70.0% |
| Combined | 40 | 25 | 38 | 62.5% |

Paired control on the 20 unmodified DocFlow images: 20/20 exact. These images share the Persian cohort’s document IDs and are scored separately.

## Per-document results

Open an ID to inspect its image. The JSON report includes the normalized OCR line used as evidence.

| Image | Language | Currency | Reference | Prediction | Outcome |
| --- | --- | --- | ---: | ---: | --- |
| [X51005444045](../data/en/X51005444045.jpg) | en | — | 11.40 | 11.40 | exact |
| [X51005605335](../data/en/X51005605335.jpg) | en | — | 21.00 | 21.00 | exact |
| [X51005663297](../data/en/X51005663297.jpg) | en | — | 599.45 | 565.60 | wrong_amount |
| [X51005663311](../data/en/X51005663311.jpg) | en | — | 7.00 | 7.00 | exact |
| [X51005711441](../data/en/X51005711441.jpg) | en | — | 6.70 | 6.70 | exact |
| [X51005757346](../data/en/X51005757346.jpg) | en | — | 26.10 | 1.48 | wrong_amount |
| [X51006334926](../data/en/X51006334926.jpg) | en | — | 29.30 | 1.66 | wrong_amount |
| [X51006401869](../data/en/X51006401869.jpg) | en | — | 19.20 | — | no_total_label |
| [X51006414711](../data/en/X51006414711.jpg) | en | — | 30.90 | 30.30 | wrong_amount |
| [X51006466056](../data/en/X51006466056.jpg) | en | — | 11.25 | 3 | wrong_amount |
| [X51006555570](../data/en/X51006555570.jpg) | en | — | 78.10 | 4.04 | wrong_amount |
| [X51006556815](../data/en/X51006556815.jpg) | en | — | 54.15 | 54.15 | exact |
| [X51006619496](../data/en/X51006619496.jpg) | en | — | 61.65 | 61.65 | exact |
| [X51006912972](../data/en/X51006912972.jpg) | en | — | 8.20 | 8.20 | exact |
| [X51006913028](../data/en/X51006913028.jpg) | en | — | 8.70 | 8.70 | exact |
| [X51007103681](../data/en/X51007103681.jpg) | en | — | 2.10 | 0.12 | wrong_amount |
| [X51007339107](../data/en/X51007339107.jpg) | en | — | 14.90 | 14.90 | exact |
| [X51008123586](../data/en/X51008123586.jpg) | en | — | 7.70 | 7.70 | exact |
| [X51008142063](../data/en/X51008142063.jpg) | en | — | 404.39 | 2.89 | wrong_amount |
| [X51008164996](../data/en/X51008164996.jpg) | en | — | 58.00 | 58.00 | exact |
| [inv_003](../data/fa/inv_003.png) | fa | IRR | 133394602 | 133394603 | wrong_amount |
| [inv_008](../data/fa/inv_008.png) | fa | IRR | 59723875 | 599723875 | wrong_amount |
| [inv_009](../data/fa/inv_009.png) | fa | IRR | 274300518 | 274300518 | exact |
| [inv_011](../data/fa/inv_011.png) | fa | IRR | 343310296 | 6 | wrong_amount |
| [inv_012](../data/fa/inv_012.png) | fa | IRR | 392414216 | 392414216 | exact |
| [inv_013](../data/fa/inv_013.png) | fa | IRR | 505972772 | 505972772 | exact |
| [inv_014](../data/fa/inv_014.png) | fa | IRR | 270780854 | — | amount_unreadable |
| [inv_018](../data/fa/inv_018.png) | fa | IRR | 406078929 | 406078929 | exact |
| [inv_019](../data/fa/inv_019.png) | fa | IRR | 162129097 | 162129097 | exact |
| [inv_021](../data/fa/inv_021.png) | fa | IRR | 160455040 | 160455040 | exact |
| [inv_022](../data/fa/inv_022.png) | fa | IRR | 442594482 | 442594482 | exact |
| [inv_023](../data/fa/inv_023.png) | fa | IRR | 133794159 | 133794159 | exact |
| [inv_027](../data/fa/inv_027.png) | fa | IRR | 427208695 | 427308695 | wrong_amount |
| [inv_028](../data/fa/inv_028.png) | fa | IRR | 455225747 | 455225747 | exact |
| [inv_029](../data/fa/inv_029.png) | fa | IRR | 259869972 | 259869972 | exact |
| [inv_037](../data/fa/inv_037.png) | fa | IRR | 80583310 | 80583310 | exact |
| [inv_039](../data/fa/inv_039.png) | fa | IRR | 321040297 | 3 | wrong_amount |
| [inv_042](../data/fa/inv_042.png) | fa | IRR | 17759024 | 17759024 | exact |
| [inv_046](../data/fa/inv_046.png) | fa | IRR | 321003925 | 321003925 | exact |
| [inv_049](../data/fa/inv_049.png) | fa | IRR | 246022651 | 246022651 | exact |
