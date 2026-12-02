<div align="center">

# 🛡️ PII Redaction Tool — Format-Preserving Document & Text Sanitizer

### *Automated PII Detection, Faker Synthetic Replacement, Streamlit Studio & OOXML Verification*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20Studio-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![python-docx](https://img.shields.io/badge/python--docx-1.2.0-2B579A?style=for-the-badge)](https://python-docx.readthedocs.io/)
[![Tests](https://img.shields.io/badge/Tests-20%20Passing-22c55e?style=for-the-badge)](tests/)
[![CI](https://img.shields.io/github/actions/workflow/status/punithkarri/pii-redaction-tool/ci.yml?style=for-the-badge&label=CI)](https://github.com/punithkarri/pii-redaction-tool/actions)

> A privacy-first Python sanitization suite offering both a **CLI document pipeline** and an **interactive Streamlit Web Studio (`app.py`)** that detects sensitive entities (`FULL_NAME`, `EMAIL`, `PHONE`, `COMPANY`, `ADDRESS`, `SSN`, `CREDIT_CARD`, `DOB`, `IP_ADDRESS`), highlights detections with XSS-safe badges, and exports format-preserved `.docx` or `.txt` files.

</div>

---

## 📸 Interactive Studio Preview

![PII Redaction Web Studio](docs/screenshots/pii-redaction-ui.png)

*Verified Streamlit UI showing synthetic sample testing, category toggles, inline entity highlighting, sanitized text output, and entity count breakdown.*

---

## 📌 Key Features & Privacy Guarantees

- **Interactive Text Redactor & Diff (`app.py`)** — Inspect plain text with color-coded category badges, switch between consistent **Synthetic Faker Replacement** and **Tag Masking (`[REDACTED_TYPE]`)**, toggle individual PII categories, and download sanitized `.txt` outputs.
- **Format-Preserving DOCX Sanitization (`src/document_processor.py`)** — Sanitizes paragraphs, nested tables, headers, footers, and hyperlinks inside `.docx` packages, with post-redaction raw OOXML leak checks (`src/main.py`).
- **Ephemeral Privacy Architecture (`src/text_sanitizer.py`)** — Text inputs and uploaded `.docx` files are processed strictly in memory / auto-cleaned temporary directories (`tempfile.TemporaryDirectory()`). Submitted data is never logged or persisted.
- **Built-In Synthetic Samples** — One-click Faker-generated corporate text and `.docx` sample downloads for safe testing without real PII.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    UI["Streamlit Web UI (app.py) / CLI (src/main.py)"] --> Sanitizer["text_sanitizer.py / DocumentProcessor"]
    Sanitizer --> Detector["PIIDetector (9 Entity Categories)"]
    Detector --> Redactor["PIIRedactor (Consistent Faker Mapping or Masks)"]
    Redactor --> Output["Sanitized Text / DOCX + OOXML Leak Verification"]
```

---

## 📁 Project Structure

```text
pii-redaction-tool/
├── .github/workflows/ci.yml              # Automated unittest & syntax CI pipeline
├── app.py                                # Interactive Streamlit privacy studio
├── Dockerfile                            # Container build (port 7860, non-root appuser)
├── src/
│   ├── main.py                           # CLI pipeline & post-redaction OOXML verifier
│   ├── text_sanitizer.py                 # Ephemeral text & DOCX byte sanitization + HTML highlighting
│   ├── document_processor.py             # DOCX paragraph/table/header/footer/hyperlink processor
│   ├── pii_detector.py                   # 9-category pattern & entity detection engine
│   └── redactor.py                       # Consistent Faker synthetic replacement engine
├── docs/screenshots/pii-redaction-ui.png # Verified Streamlit UI screenshot
├── tests/
│   ├── test_detectors.py                 # Detector unit tests (10 tests)
│   ├── test_evaluation.py                # Metric calculation tests (3 tests)
│   ├── test_redaction.py                 # Consistent redaction tests (3 tests)
│   └── test_web_sanitizer.py             # Web sanitizer, XSS escaping & DOCX roundtrip tests (4 tests)
└── requirements.txt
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

### Run the Interactive Web Studio
```bash
streamlit run app.py
```

### Run the CLI Pipeline
```bash
python -m src.main --input path/to/input.docx --output output/redacted.docx
```

### Run with Docker
```bash
docker build -t pii-redaction-tool .
docker run -p 7860:7860 pii-redaction-tool
```

---

## 🧪 Testing & Verification

Run all `20` unit and integration tests:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 👤 Author

**Karri Punith**
- GitHub: [@punithkarri](https://github.com/punithkarri)
- Portfolio: [karri-punith.vercel.app](https://karri-punith.vercel.app/)
- LinkedIn: [linkedin.com/in/karripunith](https://www.linkedin.com/in/karripunith/)
