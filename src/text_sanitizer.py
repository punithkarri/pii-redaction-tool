from __future__ import annotations

import html
import io
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import docx
from faker import Faker

from src.document_processor import DocumentProcessor
from src.pii_detector import PIIDetector
from src.redactor import PIIRedactor

ALL_PII_TYPES: list[str] = [
    "FULL_NAME",
    "EMAIL",
    "PHONE",
    "COMPANY",
    "ADDRESS",
    "SSN",
    "CREDIT_CARD",
    "DOB",
    "IP_ADDRESS",
]

TYPE_COLORS: dict[str, tuple[str, str]] = {
    "FULL_NAME": ("#dbeafe", "#1e3a8a"),
    "EMAIL": ("#fce7f3", "#831843"),
    "PHONE": ("#fef3c7", "#78350f"),
    "COMPANY": ("#ede9fe", "#4c1d95"),
    "ADDRESS": ("#dcfce7", "#14532d"),
    "SSN": ("#fee2e2", "#7f1d1d"),
    "CREDIT_CARD": ("#ffedd5", "#7c2d12"),
    "DOB": ("#e0f2fe", "#0c4a6e"),
    "IP_ADDRESS": ("#f3e8ff", "#581c87"),
}


def redact_plain_text(
    text: str,
    enabled_types: set[str] | None = None,
    mode: str = "synthetic",
) -> tuple[str, list[dict[str, Any]], dict[str, int]]:
    """Detect and redact PII spans inside plain text without persisting inputs."""
    if not text:
        return "", [], {}

    allowed = enabled_types if enabled_types is not None else set(ALL_PII_TYPES)
    detector = PIIDetector()
    redactor = PIIRedactor()

    raw_matches = detector.detect_all(text)
    matches = [m for m in raw_matches if m["type"] in allowed]
    matches_sorted = sorted(matches, key=lambda m: m["start"])

    chunks: list[str] = []
    cursor = 0
    counts: Counter[str] = Counter()
    enriched: list[dict[str, Any]] = []

    for m in matches_sorted:
        start, end = int(m["start"]), int(m["end"])
        if start < cursor:
            continue
        chunks.append(text[cursor:start])
        orig = text[start:end]
        if mode == "mask":
            repl = f"[REDACTED_{m['type']}]"
        else:
            repl = redactor.get_replacement(orig, m["type"])
        chunks.append(repl)
        cursor = end
        counts[m["type"]] += 1
        enriched.append({**m, "replacement": repl})

    chunks.append(text[cursor:])
    return "".join(chunks), enriched, dict(counts)


def build_highlighted_html(text: str, detections: list[dict[str, Any]]) -> str:
    """Render XSS-safe HTML with color-coded inline PII badges."""
    if not text:
        return "<p><em>No text provided.</em></p>"

    parts: list[str] = [
        "<div style='font-family: ui-sans-serif, system-ui, sans-serif; line-height:1.7; "
        "white-space: pre-wrap; padding: 14px; border-radius: 8px; border: 1px solid #e2e8f0; background: #ffffff; color: #0f172a;'>"
    ]
    cursor = 0
    for m in sorted(detections, key=lambda d: int(d["start"])):
        start, end = int(m["start"]), int(m["end"])
        if start < cursor:
            continue
        parts.append(html.escape(text[cursor:start]))
        bg, fg = TYPE_COLORS.get(m["type"], ("#f1f5f9", "#1e293b"))
        orig_esc = html.escape(text[start:end])
        tag_esc = html.escape(m["type"])
        parts.append(
            f"<mark style='background:{bg}; color:{fg}; padding:2px 6px; border-radius:5px; font-weight:600;'>"
            f"{orig_esc} <sup style='font-size:0.7em; opacity:0.8;'>{tag_esc}</sup></mark>"
        )
        cursor = end
    parts.append(html.escape(text[cursor:]))
    parts.append("</div>")
    return "".join(parts)


def generate_synthetic_sample_text(seed: int = 101) -> str:
    """Generate a synthetic (100% fake) corporate disclosure paragraph for safe demo testing."""
    fake = Faker("en_US")
    fake.seed_instance(seed)
    person_a = fake.name()
    email_a = fake.email()
    ip_a = fake.ipv4()
    ssn_a = fake.ssn()
    cc_a = fake.credit_card_number(card_type="visa")
    return (
        f"Compliance Notice (Synthetic Sample):\n"
        f"Primary Reviewer: {person_a} | Email: {email_a} | Phone: +91 98201 44512\n"
        f"Date of Birth: 14/08/1988 | SSN: {ssn_a} | Card: {cc_a}\n"
        f"Audit Node IP: {ip_a}\n"
        f"Registered Office: Plot No. 42, Industrial Park Phase II, Pune 411 001, Maharashtra, India"
    )


def generate_synthetic_sample_docx(seed: int = 202) -> bytes:
    """Create a synthetic (100% fake) multi-section DOCX document in memory."""
    doc = docx.Document()
    doc.add_heading("Synthetic Compliance Sample Document", level=1)
    doc.add_paragraph(generate_synthetic_sample_text(seed=seed))
    table = doc.add_table(rows=2, cols=3)
    table.rows[0].cells[0].text = "Contact"
    table.rows[0].cells[1].text = "Email"
    table.rows[0].cells[2].text = "Server IP"
    fake = Faker("en_US")
    fake.seed_instance(seed + 1)
    table.rows[1].cells[0].text = "+91 98111 22334"
    table.rows[1].cells[1].text = fake.email()
    table.rows[1].cells[2].text = fake.ipv4()

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def redact_docx_bytes(file_bytes: bytes) -> tuple[bytes, dict[str, Any]]:
    """Redact an uploaded DOCX package purely inside an ephemeral temp dir that auto-cleans."""
    if not file_bytes:
        raise ValueError("Uploaded DOCX file is empty.")

    with tempfile.TemporaryDirectory() as tmp_dir:
        in_path = Path(tmp_dir) / "input.docx"
        out_path = Path(tmp_dir) / "redacted.docx"
        in_path.write_bytes(file_bytes)

        processor = DocumentProcessor(str(in_path), str(out_path))
        stats = processor.process()
        redacted_bytes = out_path.read_bytes()
    return redacted_bytes, stats
