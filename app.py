from __future__ import annotations

import pandas as pd
import streamlit as st

from src.text_sanitizer import (
    ALL_PII_TYPES,
    build_highlighted_html,
    generate_synthetic_sample_docx,
    generate_synthetic_sample_text,
    redact_docx_bytes,
    redact_plain_text,
)

st.set_page_config(
    page_title="PII Redaction & Sanitization Studio",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ PII Redaction & Format-Preserving Document Sanitizer")
st.caption("Detect, highlight, and sanitize sensitive personal and corporate identifiers in text and DOCX files.")

st.info(
    "**Privacy Guarantee:** All text and DOCX uploads are processed ephemerally in memory / auto-deleted temporary storage. "
    "Submitted inputs are **never logged, retained, or transmitted** to external third-party APIs."
)

with st.sidebar:
    st.header("Redaction Controls")
    mode = st.radio(
        "Replacement Strategy",
        options=["synthetic", "mask"],
        format_func=lambda m: "Synthetic Replacement (Faker)" if m == "synthetic" else "Tag Masking ([REDACTED_TYPE])",
    )
    selected_types = st.multiselect(
        "PII Categories to Redact",
        options=ALL_PII_TYPES,
        default=ALL_PII_TYPES,
    )
    st.markdown("---")
    if st.button("Load Synthetic Sample Text", use_container_width=True):
        st.session_state["sample_text"] = generate_synthetic_sample_text()

tab_text, tab_docx = st.tabs(["📝 Interactive Text Redactor", "📄 Format-Preserving DOCX Redactor"])

with tab_text:
    default_txt = st.session_state.get("sample_text", generate_synthetic_sample_text())
    user_text = st.text_area("Input Text to Scan & Redact", value=default_txt, height=180)

    if st.button("Scan & Redact Text", type="primary"):
        redacted, detections, counts = redact_plain_text(
            user_text,
            enabled_types=set(selected_types),
            mode=mode,
        )

        total_hits = sum(counts.values())
        m_cols = st.columns(3)
        m_cols[0].metric("Detected PII Spans", total_hits)
        m_cols[1].metric("Distinct Categories", len(counts))
        m_cols[2].metric("Strategy", "Synthetic (Faker)" if mode == "synthetic" else "Mask Tags")

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Detected Entity Highlighting")
            st.markdown(build_highlighted_html(user_text, detections), unsafe_allow_html=True)
        with c2:
            st.subheader("Sanitized Output")
            st.text_area("Redacted Text", value=redacted, height=220, label_visibility="collapsed")
            st.download_button(
                "Download Redacted Text (.txt)",
                data=redacted.encode("utf-8"),
                file_name="redacted_output.txt",
                mime="text/plain",
            )

        if counts:
            st.subheader("Entity Counts Breakdown")
            st.dataframe(
                pd.DataFrame(
                    [{"Category": k, "Count": v} for k, v in sorted(counts.items(), key=lambda kv: -kv[1])]
                ),
                use_container_width=True,
                hide_index=True,
            )

with tab_docx:
    st.markdown(
        "Upload a `.docx` file to sanitize paragraphs, tables, headers, footers, and hyperlinks while preserving document formatting."
    )
    st.download_button(
        "Download Synthetic Sample (.docx) to Test",
        data=generate_synthetic_sample_docx(),
        file_name="synthetic_sample_pii.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

    uploaded_docx = st.file_uploader("Upload DOCX Document", type=["docx"])
    if uploaded_docx is not None and st.button("Redact DOCX Document", type="primary"):
        try:
            raw_bytes = uploaded_docx.getvalue()
            out_bytes, stats = redact_docx_bytes(raw_bytes)
            st.success("DOCX sanitization completed in memory.")

            s_cols = st.columns(4)
            s_cols[0].metric("Paragraphs", stats.get("paragraphs_processed", 0))
            s_cols[1].metric("Tables", stats.get("tables_processed", 0))
            s_cols[2].metric("Headers/Footers", stats.get("headers_processed", 0) + stats.get("footers_processed", 0))
            s_cols[3].metric("Total Replacements", stats.get("replacements", 0))

            cat_counts = stats.get("detections_by_category", {})
            if cat_counts:
                st.dataframe(
                    pd.DataFrame(
                        [{"Category": k, "Detections": v} for k, v in sorted(cat_counts.items())]
                    ),
                    use_container_width=True,
                    hide_index=True,
                )

            st.download_button(
                "Download Sanitized DOCX",
                data=out_bytes,
                file_name=f"redacted_{uploaded_docx.name}",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        except Exception as exc:
            st.error(f"Could not process uploaded DOCX: {type(exc).__name__}: {exc}")
