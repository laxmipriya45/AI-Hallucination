import json
from pathlib import Path

import pandas as pd
import pytest

allure = pytest.importorskip("allure")

REPORT_PATH = Path("Hallucination_Report.xlsx")


def load_report_rows():
    if not REPORT_PATH.exists():
        pytest.skip("Run test_hallucination.py first to generate Hallucination_Report.xlsx")

    df = pd.read_excel(REPORT_PATH, sheet_name="All Results")
    df.columns = df.columns.str.strip()
    return df.to_dict("records")


def load_summary_rows():
    if not REPORT_PATH.exists():
        return []

    df = pd.read_excel(REPORT_PATH, sheet_name="Overall Summary")
    df.columns = df.columns.str.strip()
    return df.to_dict("records")


def percentage_to_float(value):
    if pd.isna(value):
        return 0

    text = str(value).strip()
    if text.lower() == "no issue found":
        return 0

    return float(text.replace("%", ""))


@pytest.mark.parametrize("row", load_report_rows())
def test_hallucination_percentages(row):
    question = row["Question"]
    answer = row["AI Response"]

    percentages = {
        "Fabricated %": row["Fabricated %"],
        "Factual %": row["Factual %"],
        "Logical %": row["Logical %"],
        "Contextual %": row["Contextual %"],
    }

    allure.dynamic.title(str(question))
    allure.dynamic.feature("Hallucination Evaluation")
    allure.dynamic.story("Prompt-level hallucination percentages")

    allure.attach(str(question), name="Question", attachment_type=allure.attachment_type.TEXT)
    allure.attach(str(answer), name="AI Response", attachment_type=allure.attachment_type.TEXT)
    allure.attach(
        json.dumps(percentages, indent=2),
        name="Hallucination Percentages",
        attachment_type=allure.attachment_type.JSON,
    )

    for label, value in percentages.items():
        assert 0 <= percentage_to_float(value) <= 100, f"{label} must be between 0 and 100"


def test_overall_hallucination_summary():
    summary_rows = load_summary_rows()

    allure.dynamic.title("Overall hallucination percentage summary")
    allure.dynamic.feature("Hallucination Evaluation")
    allure.dynamic.story("Overall type percentages")
    allure.attach(
        json.dumps(summary_rows, indent=2),
        name="Overall Summary",
        attachment_type=allure.attachment_type.JSON,
    )

    assert summary_rows, "Overall Summary sheet should not be empty"
    for row in summary_rows:
        overall_percentage = row.get("Overall Percentage", row.get("Overall Type Percentage"))
        assert 0 <= percentage_to_float(overall_percentage) <= 100
