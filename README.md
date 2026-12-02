<div align="center">

# 🛡️ PII Redaction Tool — Format-Preserving DOCX Sanitizer

### *Automated PII Detection, Synthetic Replacement & XML Verification Pipeline*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![python-docx](https://img.shields.io/badge/python--docx-1.2.0-2B579A?style=for-the-badge)](https://python-docx.readthedocs.io/)
[![Tests](https://img.shields.io/badge/Tests-16%20Passing-22c55e?style=for-the-badge)](tests/)
[![CI](https://img.shields.io/github/actions/workflow/status/punithkarri/pii-redaction-tool/ci.yml?style=for-the-badge&label=CI)](https://github.com/punithkarri/pii-redaction-tool/actions)

> A modular Python document-sanitization pipeline that detects sensitive entities inside complex `.docx` files—across paragraphs, nested tables, headers, footers, hyperlinks, and XML metadata—and replaces them deterministically with realistic synthetic values via Faker while preserving document layout.

</div>

---

## 📌 Overview

Sensitive financial, legal, and compliance documents (such as Red Herring Prospectuses and corporate disclosures) routinely mix structured formatting with embedded PII across headers, tables, `mailto:` hyperlinks, and XML properties. Naive text find-and-replace corrupts layout or leaks metadata inside the underlying OOXML zip archive.

**PII Redaction Tool** processes `.docx` packages end-to-end:
1. Extracts and inspects visible paragraphs, tables, headers, and footers (`src/document_processor.py`).
2. Detects structured and unstructured PII categories (`src/pii_detector.py`).
3. Replaces detected values consistently using deterministic/synthetic mappings (`src/redactor.py`).
4. Runs post-redaction verification against both rendered text **and** the full raw OOXML XML/`rels` archive (`src/main.py`) to surface any residual PII or unredacted `mailto:` targets.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    Input[".docx Input"] --> Processor["DocumentProcessor (src/document_processor.py)"]
    Processor --> Detector["PIIDetector (src/pii_detector.py)"]
    Detector --> Redactor["Synthetic Redactor (Faker)"]
    Redactor --> OutDoc[".docx Redacted Output"]
    OutDoc --> Verify["XML + Text Leak Verifier (src/main.py)"]
    Verify --> Summary["verification_summary.txt"]
```

---

## 📁 Project Structure

```text
pii-redaction-tool/
├── .github/workflows/ci.yml      # Automated unittest workflow
├── src/
│   ├── main.py                   # CLI entry point & OOXML post-redaction audit
│   ├── document_processor.py     # Paragraphs, tables, headers & footers processor
│   ├── pii_detector.py           # Pattern & entity detection engine
│   └── redactor.py               # Mapping & synthetic replacement engine
├── evaluation/
│   └── evaluate.py               # Benchmark evaluator (uses local ground_truth.json when present)
├── tests/
│   ├── test_detectors.py         # Detector unit tests
│   ├── test_redaction.py         # Document redaction unit tests
│   └── test_evaluation.py        # Evaluation script unit tests
├── run_redaction.py              # Root runner script
├── requirements.txt              # python-docx==1.2.0, faker==40.36.0
└── README.md
```

---

## ⚙️ Installation & Running Locally

```bash
git clone https://github.com/punithkarri/pii-redaction-tool.git
cd pii-redaction-tool
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Run the CLI pipeline on a `.docx` file:
```bash
python -m src.main --input path/to/input.docx --output output/redacted.docx
```

---

## 🧪 Testing & Evaluation

Run the unit test suite (`16` tests across `tests/test_detectors.py`, `tests/test_redaction.py`, and `tests/test_evaluation.py`):

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

*(Note: Optional benchmark ground-truth evaluation runs via `python evaluation/evaluate.py` when `evaluation/ground_truth.json` is provided locally; sensitive source documents and ground truth labels are excluded from version control.)*

---

## 👤 Author

**Karri Punith**
- GitHub: [@punithkarri](https://github.com/punithkarri)
- Portfolio: [karri-punith.vercel.app](https://karri-punith.vercel.app/)
- LinkedIn: [linkedin.com/in/karripunith](https://www.linkedin.com/in/karripunith/)
