"""
Tests for the PDF report compiler.

Verifies that the PDF compiler successfully writes a valid PDF file
and does not raise styling or layout exceptions.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pdf_compiler import compile_pdf


@pytest.fixture
def sample_report_text():
    """Return sample report content for PDF compilation testing."""
    return """# Executive Summary

This report provides an analysis of the technology sector for Q3 2024.
Key findings indicate strong growth across cloud computing and AI segments.

## Market Overview

The global technology market continues to expand, driven by enterprise
digital transformation initiatives and consumer demand for smart devices.

- Cloud computing revenue grew 22% year-over-year
- AI/ML investments reached record levels of $150B globally
- Semiconductor supply chains have largely stabilized

## Financial Analysis

Revenue metrics across top tech companies show healthy margins:

**Key Metrics:**
- Average revenue growth: 15.3%
- Average P/E ratio: 32.4
- Sector market cap: $12.5 trillion

## Key Trends & Insights

1. Generative AI adoption is accelerating across enterprise verticals
2. Cloud infrastructure spending shows no signs of slowing
3. Cybersecurity remains a critical investment priority

## Conclusions & Outlook

The tech sector demonstrates resilient fundamentals heading into Q4.
We expect continued growth driven by AI integration and cloud migration.
"""


@pytest.fixture
def sample_metrics_markdown():
    """Return sample Markdown metrics table."""
    return """
|          | Revenue_B | Net_Income_B | Market_Cap_B | PE_Ratio |
|----------|-----------|--------------|--------------|----------|
| count    | 10        | 10           | 10           | 10       |
| mean     | 151.72    | 38.26        | 1497.50      | 46.97    |
| std      | 174.84    | 35.21        | 1051.71      | 56.35    |
| min      | 23.60     | -1.61        | 145.00       | -42.50   |
| 25%      | 51.35     | 7.76         | 261.25       | 28.08    |
| 50%      | 95.84     | 27.09        | 1062.50      | 34.83    |
| 75%      | 254.38    | 61.57        | 2170.00      | 60.08    |
| max      | 574.78    | 100.91       | 3120.00      | 180.00   |
"""


class TestPdfCompiler:
    """Test suite for the PDF report compiler."""

    def test_pdf_created_successfully(self, tmp_path, sample_report_text):
        """Verify that a PDF file is created without exceptions."""
        output_path = str(tmp_path / "test_report.pdf")
        result = compile_pdf(
            report_text=sample_report_text,
            query="Tech Sector Q3 Analysis",
            output_path=output_path,
        )
        assert os.path.exists(result)
        assert result.endswith(".pdf")

    def test_pdf_file_not_empty(self, tmp_path, sample_report_text):
        """Verify the generated PDF has non-trivial file size."""
        output_path = str(tmp_path / "test_report.pdf")
        compile_pdf(
            report_text=sample_report_text,
            query="Test Query",
            output_path=output_path,
        )
        file_size = os.path.getsize(output_path)
        assert file_size > 1000, f"PDF too small ({file_size} bytes), likely malformed"

    def test_pdf_starts_with_magic_bytes(self, tmp_path, sample_report_text):
        """Verify the file begins with the PDF magic bytes (%PDF)."""
        output_path = str(tmp_path / "test_report.pdf")
        compile_pdf(
            report_text=sample_report_text,
            query="Validation Test",
            output_path=output_path,
        )
        with open(output_path, "rb") as f:
            header = f.read(5)
        assert header == b"%PDF-", f"Invalid PDF header: {header}"

    def test_pdf_with_metrics_table(
        self, tmp_path, sample_report_text, sample_metrics_markdown
    ):
        """Verify PDF compilation succeeds when metrics table is included."""
        output_path = str(tmp_path / "test_with_metrics.pdf")
        result = compile_pdf(
            report_text=sample_report_text,
            query="Metrics Table Test",
            metrics_markdown=sample_metrics_markdown,
            output_path=output_path,
        )
        assert os.path.exists(result)
        # PDF with metrics should be larger than without
        file_size = os.path.getsize(output_path)
        assert file_size > 2000, "PDF with metrics table is suspiciously small"

    def test_pdf_with_empty_report(self, tmp_path):
        """Verify PDF compilation handles empty report text gracefully."""
        output_path = str(tmp_path / "empty_report.pdf")
        result = compile_pdf(
            report_text="",
            query="Empty Test",
            output_path=output_path,
        )
        assert os.path.exists(result)

    def test_pdf_with_special_characters(self, tmp_path):
        """Verify PDF handles special characters without crashing."""
        report = (
            "# Report with Special Characters\n\n"
            "Revenue was $100B — a 15% increase.\n"
            "Companies: Apple, Google & Microsoft.\n"
            'Analyst said: "Growth is strong."\n'
        )
        output_path = str(tmp_path / "special_chars.pdf")
        result = compile_pdf(
            report_text=report,
            query="Special <chars> & 'test'",
            output_path=output_path,
        )
        assert os.path.exists(result)

    def test_output_directory_created(self, tmp_path):
        """Verify the compiler creates output directories if they don't exist."""
        nested_path = str(tmp_path / "nested" / "dir" / "report.pdf")
        result = compile_pdf(
            report_text="# Test\nSimple content.",
            query="Dir Test",
            output_path=nested_path,
        )
        assert os.path.exists(result)
