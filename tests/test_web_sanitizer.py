import unittest

from src.text_sanitizer import (
    build_highlighted_html,
    generate_synthetic_sample_docx,
    generate_synthetic_sample_text,
    redact_docx_bytes,
    redact_plain_text,
)


class TestWebSanitizer(unittest.TestCase):
    def test_category_filtering_and_mask_mode(self):
        sample = "Contact alice@company.org or IP 192.168.10.22 immediately."
        redacted_email_only, detections, counts = redact_plain_text(
            sample, enabled_types={"EMAIL"}, mode="mask"
        )
        self.assertIn("[REDACTED_EMAIL]", redacted_email_only)
        self.assertIn("192.168.10.22", redacted_email_only)
        self.assertEqual(counts, {"EMAIL": 1})
        self.assertEqual(len(detections), 1)

    def test_html_highlighting_escapes_script_tags(self):
        sample = "<script>alert(1)</script> mail: user@domain.com"
        _, detections, _ = redact_plain_text(sample, enabled_types={"EMAIL"})
        rendered = build_highlighted_html(sample, detections)
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertIn("<mark", rendered)

    def test_synthetic_docx_bytes_redaction_roundtrip(self):
        raw_docx = generate_synthetic_sample_docx(seed=77)
        redacted_docx, stats = redact_docx_bytes(raw_docx)
        self.assertGreater(len(redacted_docx), 1000)
        self.assertGreater(stats.get("replacements", 0), 0)

    def test_sample_text_generation(self):
        txt = generate_synthetic_sample_text(seed=55)
        self.assertIn("@", txt)
        self.assertIn("SSN:", txt)


if __name__ == "__main__":
    unittest.main()
