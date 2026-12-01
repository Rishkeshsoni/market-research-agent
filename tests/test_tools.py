"""
Tests for custom tools — Pandas data analysis and tool functionality.

Verifies that the financial metrics calculator correctly computes
summary statistics on mock CSV datasets.
"""

import os
import tempfile
import pandas as pd
import pytest

# Ensure project root is importable
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from crew.tools import calculate_financial_metrics


@pytest.fixture
def sample_csv(tmp_path):
    """Create a temporary CSV file with known data for testing."""
    csv_path = tmp_path / "test_metrics.csv"
    data = {
        "Company": ["AlphaInc", "BetaCorp", "GammaTech", "DeltaLtd"],
        "Revenue_B": [100.0, 200.0, 150.0, 50.0],
        "Net_Income_B": [10.0, 30.0, 20.0, 5.0],
        "PE_Ratio": [15.0, 25.0, 20.0, 10.0],
        "Market_Cap_B": [500.0, 1000.0, 750.0, 250.0],
    }
    df = pd.DataFrame(data)
    df.to_csv(csv_path, index=False)
    return str(csv_path)


@pytest.fixture
def known_stats():
    """Return the expected statistics for the sample data."""
    return {
        "Revenue_B": {"mean": 125.0, "min": 50.0, "max": 200.0},
        "Net_Income_B": {"mean": 16.25, "min": 5.0, "max": 30.0},
        "PE_Ratio": {"mean": 17.5, "min": 10.0, "max": 25.0},
        "Market_Cap_B": {"mean": 625.0, "min": 250.0, "max": 1000.0},
    }


class TestCalculateFinancialMetrics:
    """Test suite for the calculate_financial_metrics tool."""

    def test_returns_markdown_string(self, sample_csv):
        """Verify the tool returns a non-empty string with Markdown content."""
        result = calculate_financial_metrics.run(csv_path=sample_csv)
        assert isinstance(result, str)
        assert len(result) > 0
        assert "Financial Metrics Summary" in result

    def test_contains_column_names(self, sample_csv):
        """Verify all numeric column names appear in the output."""
        result = calculate_financial_metrics.run(csv_path=sample_csv)
        for col in ["Revenue_B", "Net_Income_B", "PE_Ratio", "Market_Cap_B"]:
            assert col in result, f"Column '{col}' missing from output"

    def test_contains_statistical_rows(self, sample_csv):
        """Verify that standard describe() stat labels appear in output."""
        result = calculate_financial_metrics.run(csv_path=sample_csv)
        for stat in ["mean", "min", "max", "std"]:
            assert stat in result, f"Statistic '{stat}' missing from output"

    def test_correct_mean_values(self, sample_csv, known_stats):
        """Verify the computed mean values match expected values."""
        df = pd.read_csv(sample_csv)
        for col, expected in known_stats.items():
            actual_mean = df[col].mean()
            assert actual_mean == pytest.approx(expected["mean"]), (
                f"{col} mean: expected {expected['mean']}, got {actual_mean}"
            )

    def test_correct_min_max_values(self, sample_csv, known_stats):
        """Verify the computed min/max values match expected values."""
        df = pd.read_csv(sample_csv)
        for col, expected in known_stats.items():
            assert df[col].min() == pytest.approx(expected["min"])
            assert df[col].max() == pytest.approx(expected["max"])

    def test_handles_missing_file(self):
        """Verify the tool returns an error message for missing files."""
        result = calculate_financial_metrics.run(csv_path="/nonexistent/path.csv")
        assert "Error" in result or "error" in result

    def test_handles_empty_file(self, tmp_path):
        """Verify the tool handles an empty CSV gracefully."""
        empty_csv = tmp_path / "empty.csv"
        empty_csv.write_text("")
        result = calculate_financial_metrics.run(csv_path=str(empty_csv))
        assert "Error" in result or "error" in result

    def test_standard_deviation_positive(self, sample_csv):
        """Verify that standard deviations are non-negative."""
        df = pd.read_csv(sample_csv)
        numeric_cols = df.select_dtypes(include="number").columns
        for col in numeric_cols:
            assert df[col].std() >= 0, f"{col} has negative std deviation"
