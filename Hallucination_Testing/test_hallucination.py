import pandas as pd
import argparse
import json
import re

try:
    import ollama
except ImportError:
    ollama = None

HALLUCINATION_TYPES = {
    "Fabricated": "Fabricated %",
    "Factual": "Factual %",
    "Logical": "Logical %",
    "Contextual": "Contextual %",
}


def parse_args():
    parser = argparse.ArgumentParser(description="Generate hallucination test report.")
    parser.add_argument(
        "--input",
        default="Data.xlsx",
        help="Excel file with a Question column. Default: Data.xlsx"
    )
    parser.add_argument(
        "--output",
        default="Hallucination_Report.xlsx",
        help="Report file to create. Default: Hallucination_Report.xlsx"
    )
    parser.add_argument(
        "--model",
        default="llama3",
        help="Ollama model name. Default: llama3"
    )
    parser.add_argument(
        "--use-existing-responses",
        action="store_true",
        help="Use the AI Response column from the input file instead of calling Ollama."
    )
    parser.add_argument(
        "--use-existing-percentages",
        action="store_true",
        help="Use percentage columns from the input file instead of asking Ollama to score responses."
    )
    return parser.parse_args()


def clamp_percentage(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0

    return max(0, min(100, number))


def format_percentage_for_report(value):
    if value == "":
        return ""

    number = clamp_percentage(value)
    return f"{number:g}%"


def parse_json_response(content):
    content = content.strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise ValueError(f"Ollama did not return JSON: {content}")

        json_text = match.group(0)
        try:
            return json.loads(json_text)
        except json.JSONDecodeError:
            repaired_json = re.sub(r"'", '"', json_text)
            repaired_json = re.sub(r"([{,]\s*)([A-Za-z_][A-Za-z0-9_ ]*)(\s*:)", r'\1"\2"\3', repaired_json)
            repaired_json = re.sub(r",\s*}", "}", repaired_json)
            return json.loads(repaired_json)


def extract_percentage(content, key):
    pattern = rf"{key}\s*['\"]?\s*:\s*['\"]?(\d+(?:\.\d+)?)"
    match = re.search(pattern, content, re.IGNORECASE)
    if not match:
        return 0
    return clamp_percentage(match.group(1))


def safe_parse_response(content, include_answer=False):
    try:
        data = parse_json_response(content)
    except (ValueError, json.JSONDecodeError):
        data = {
            "fabricated": extract_percentage(content, "fabricated"),
            "factual": extract_percentage(content, "factual"),
            "logical": extract_percentage(content, "logical"),
            "contextual": extract_percentage(content, "contextual"),
        }
        if include_answer:
            answer_match = re.search(r"answer\s*['\"]?\s*:\s*['\"]?(.+?)(?:['\"]?\s*,\s*['\"]?fabricated|$)", content, re.IGNORECASE | re.DOTALL)
            data["answer"] = answer_match.group(1).strip() if answer_match else ""

    return data


def ollama_chat_json(model, messages):
    if ollama is None:
        raise RuntimeError(
            "The ollama package is required unless --use-existing-percentages is used."
        )

    try:
        return ollama.chat(
            model=model,
            format="json",
            messages=messages
        )
    except TypeError:
        return ollama.chat(
            model=model,
            messages=messages
        )


def generate_answer_and_percentages(question, expected_answer, model):
    reference_text = ""
    if expected_answer:
        reference_text = f"\n\nExpected Answer:\n{expected_answer}"

    result = ollama_chat_json(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Generate an answer and evaluate hallucination risk. "
                    "If an Expected Answer is provided, compare the answer against it. "
                    "If no Expected Answer is provided, use generally accepted facts. "
                    "Return only valid JSON with double quotes and these keys: answer, fabricated, factual, logical, contextual. "
                    "The answer must be exactly 2 short lines. "
                    "Percentages must be numbers from 0 to 100. "
                    "fabricated means invented or unsupported details. "
                    "factual means incorrect factual claims. "
                    "logical means contradiction or bad reasoning. "
                    "contextual means the answer does not match the question."
                )
            },
            {
                "role": "user",
                "content": f"Question:\n{question}{reference_text}"
            }
        ]
    )

    data = safe_parse_response(result["message"]["content"], include_answer=True)
    return {
        "answer": str(data.get("answer", "")).strip(),
        "Fabricated %": clamp_percentage(data.get("fabricated", 0)),
        "Factual %": clamp_percentage(data.get("factual", 0)),
        "Logical %": clamp_percentage(data.get("logical", 0)),
        "Contextual %": clamp_percentage(data.get("contextual", 0)),
    }


def evaluate_existing_answer(question, answer, expected_answer, model):
    reference_text = ""
    if expected_answer:
        reference_text = f"\n\nExpected Answer:\n{expected_answer}"

    result = ollama_chat_json(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Evaluate hallucination risk for the given question and answer. "
                    "If an Expected Answer is provided, compare the answer against it. "
                    "If no Expected Answer is provided, use generally accepted facts. "
                    "Return only valid JSON with double quotes and these keys: fabricated, factual, logical, contextual. "
                    "Percentages must be numbers from 0 to 100. "
                    "fabricated means invented or unsupported details. "
                    "factual means incorrect factual claims. "
                    "logical means contradiction or bad reasoning. "
                    "contextual means the answer does not match the question."
                )
            },
            {
                "role": "user",
                "content": f"Question:\n{question}\n\nAnswer:\n{answer}{reference_text}"
            }
        ]
    )

    data = safe_parse_response(result["message"]["content"])
    return {
        "Fabricated %": clamp_percentage(data.get("fabricated", 0)),
        "Factual %": clamp_percentage(data.get("factual", 0)),
        "Logical %": clamp_percentage(data.get("logical", 0)),
        "Contextual %": clamp_percentage(data.get("contextual", 0)),
    }


def main():
    # -----------------------------
    # Read Excel File
    # -----------------------------

    args = parse_args()
    df = pd.read_excel(args.input)

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    if args.use_existing_responses and "AI Response" not in df.columns:
        raise ValueError("--use-existing-responses requires an 'AI Response' column in the input file.")

    if args.use_existing_percentages:
        missing_columns = [
            column for column in HALLUCINATION_TYPES.values()
            if column not in df.columns
        ]
        if missing_columns:
            raise ValueError(
                "--use-existing-percentages requires these columns: "
                + ", ".join(missing_columns)
            )
        if "AI Response" not in df.columns:
            raise ValueError("--use-existing-percentages requires an 'AI Response' column in the input file.")

    valid_input_count = df["Question"].notna().sum()
    if valid_input_count < 10:
        raise ValueError("Please add at least 10 prompts in the Question column before running the report.")

    # -----------------------------
    # Create Empty Lists
    # -----------------------------

    ai_responses = []
    fabricated_percentages = []
    factual_percentages = []
    logical_percentages = []
    contextual_percentages = []

    # -----------------------------
    # Main Loop
    # -----------------------------

    for index, row in df.iterrows():

        # Skip empty rows
        if pd.isna(row["Question"]):
            ai_responses.append("")
            fabricated_percentages.append("")
            factual_percentages.append("")
            logical_percentages.append("")
            contextual_percentages.append("")
            continue

        question = row["Question"]
        expected_answer = ""
        if "Expected Answer" in df.columns and pd.notna(row["Expected Answer"]):
            expected_answer = str(row["Expected Answer"]).strip()

        print("\n==============================")
        print("PROMPT:")
        print(question)

        if args.use_existing_percentages:
            answer = row["AI Response"]
            if pd.isna(answer):
                answer = ""
            percentages = {
                percentage_column: clamp_percentage(row[percentage_column])
                for percentage_column in HALLUCINATION_TYPES.values()
            }
        elif args.use_existing_responses:
            answer = row["AI Response"]
            if pd.isna(answer):
                answer = ""
            percentages = evaluate_existing_answer(question, answer, expected_answer, args.model)
        else:
            generated = generate_answer_and_percentages(question, expected_answer, args.model)
            answer = generated["answer"]
            percentages = generated

        print("\nAI RESPONSE:")
        print(answer)

        # Store AI Response
        ai_responses.append(answer)

        fabricated_percentage = percentages["Fabricated %"]
        factual_percentage = percentages["Factual %"]
        logical_percentage = percentages["Logical %"]
        contextual_percentage = percentages["Contextual %"]

        fabricated_percentages.append(fabricated_percentage)
        factual_percentages.append(factual_percentage)
        logical_percentages.append(logical_percentage)
        contextual_percentages.append(contextual_percentage)

        # -----------------------------
        # Print Results
        # -----------------------------

        print("\nHALLUCINATION PERCENTAGE")
        print("Fabricated % :", f"{fabricated_percentage:.2f}%")
        print("Factual %    :", f"{factual_percentage:.2f}%")
        print("Logical %    :", f"{logical_percentage:.2f}%")
        print("Contextual % :", f"{contextual_percentage:.2f}%")

    # -----------------------------
    # Add New Columns
    # -----------------------------

    df["AI Response"] = ai_responses
    df["Fabricated %"] = fabricated_percentages
    df["Factual %"] = factual_percentages
    df["Logical %"] = logical_percentages
    df["Contextual %"] = contextual_percentages

    visible_columns = [
        "Question",
        "AI Response",
        "Fabricated %",
        "Factual %",
        "Logical %",
        "Contextual %",
    ]
    if "Expected Answer" in df.columns:
        visible_columns.insert(1, "Expected Answer")

    visible_df = df[visible_columns].copy()

    valid_rows = df[df["Question"].notna()].copy()
    total_inputs = len(valid_rows)

    summary_rows = []
    for hallucination_type, percentage_column in HALLUCINATION_TYPES.items():
        overall_percentage = pd.to_numeric(
            valid_rows[percentage_column],
            errors="coerce"
        ).mean()

        summary_rows.append({
            "Hallucination Type": hallucination_type,
            "Total Inputs": total_inputs,
            "Overall Percentage": overall_percentage if pd.notna(overall_percentage) else 0
        })

    summary_df = pd.DataFrame(summary_rows)
    summary_display_df = summary_df.copy()
    summary_display_df["Overall Percentage"] = summary_display_df["Overall Percentage"].apply(
        format_percentage_for_report
    )

    report_df = visible_df.copy()
    for percentage_column in HALLUCINATION_TYPES.values():
        report_df[percentage_column] = report_df[percentage_column].apply(format_percentage_for_report)

    # -----------------------------
    # Save Final Report
    # -----------------------------

    with pd.ExcelWriter(args.output, engine="openpyxl") as writer:
        for hallucination_type, percentage_column in HALLUCINATION_TYPES.items():
            overall_percentage = summary_df.loc[
                summary_df["Hallucination Type"] == hallucination_type,
                "Overall Percentage"
            ].iloc[0]

            type_df = report_df[[
                "Question",
                "AI Response",
                percentage_column
            ]].copy()

            overall_row = {column: "" for column in type_df.columns}
            overall_row["AI Response"] = f"Overall {hallucination_type} Percentage"
            overall_row[percentage_column] = format_percentage_for_report(overall_percentage)
            type_df.loc[len(type_df)] = overall_row
            type_df.to_excel(writer, sheet_name=hallucination_type, index=False)

    print("\n===================================")
    print("Report Generated Successfully!")
    print(f"{args.output} Created with separate sheets and percentages")
    print("===================================")


if __name__ == "__main__":
    main()
