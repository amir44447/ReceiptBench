# Data and OCR weights

| Asset | Source and attribution | Terms | Changes in ReceiptBench |
| --- | --- | --- | --- |
| English receipts | Zheng Huang et al., ICDAR 2019 Robust Reading Challenge on Scanned Receipts OCR and Information Extraction. Packaged by jsdnrs. [Pinned release](https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE/tree/bffe40c26759f3376ec2b3ae9031dbba54cd587c) | [CC BY 4.0](licenses/sroie-license.txt) · [upstream notice](licenses/sroie-notice.txt) | Selected 20 train records. Copied the JPEG bytes and total field. |
| Persian invoices | Aria AI Engineering Team, DocFlow Invoice Samples FA. [Pinned release](https://huggingface.co/datasets/alirezaaminzadeh/docflow-invoice-samples-fa/tree/b9c7f78773612536a982c3fb76c45c08c29dbb5c) | [Apache 2.0](licenses/apache.txt) | Selected 20 synthetic records tagged fa. Original PNGs are the controls. ReceiptBench re-rendered the same records with Persian field labels, Persian digits, grouping marks and right-to-left layout. |
| Rendering font | Vazirmatn Regular by Saber Rastikerdar and contributors. [v33.003](https://github.com/rastikerdar/vazirmatn/tree/83629f877e8f084cc07b47030b5d3a0ff06c76ec) | [SIL Open Font License 1.1](licenses/OFL.txt) | Unmodified font file. |
| English and Persian LSTM weights | Tesseract OCR project, tessdata_fast. [Pinned upstream tree](https://github.com/tesseract-ocr/tessdata_fast/tree/87416418657359cb625c412a48b6e1d6d41c29bd) | [Apache 2.0](licenses/apache.txt) | Copied eng.traineddata and fas.traineddata byte for byte. |
