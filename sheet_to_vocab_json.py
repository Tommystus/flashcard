"""
Convert Google Sheet vocabulary data to JSON matching vocab_datetime.json schema.
"""

import argparse
import csv
import io
import json
import re
import sys
import urllib.request
from pathlib import Path


DEFAULT_SHEET_URL = (
    "https://docs.google.com/spreadsheets/d/1mozH23CAtzEo0ok5t4qZyG_g6CPdwnjNdFh7cWwMAiU/edit?usp=sharing"
)
DEFAULT_TEMPLATE_FILE = "vocab_datetime.json"
DEFAULT_OUTPUT_FILE = "vocab_output.json"


def get_template_columns(template_path: str | Path) -> list[str]:
    """Read the template JSON file and return the list of target column names in order."""
    path = Path(template_path)
    if not path.is_file():
        raise FileNotFoundError(f"Template file not found: {template_path}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list) or not data:
        raise ValueError(f"Template {template_path} must be a non-empty list of objects.")

    first_item = data[0]
    if not isinstance(first_item, dict):
        raise ValueError(f"Items in {template_path} must be JSON objects (dictionaries).")

    return list(first_item.keys())


def convert_sheet_url_to_csv_url(sheet_url: str) -> str:
    """Extract sheet ID and optional gid, returning direct CSV export URL."""
    # Match spreadsheet ID: /spreadsheets/d/<SHEET_ID>
    match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", sheet_url)
    if not match:
        raise ValueError(f"Could not extract Google Spreadsheet ID from URL: {sheet_url}")

    sheet_id = match.group(1)

    # Check for gid (sheet index) in query parameters or hash
    gid_match = re.search(r"[?&#]gid=([0-9]+)", sheet_url)
    csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    if gid_match:
        csv_url += f"&gid={gid_match.group(1)}"

    return csv_url


def fetch_csv_content(csv_url: str) -> str:
    """Download CSV text from the Google Sheets export URL."""
    req = urllib.request.Request(
        csv_url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
    )
    with urllib.request.urlopen(req) as resp:
        content_bytes = resp.read()
    return content_bytes.decode("utf-8")


def process_sheet_data(csv_text: str, target_columns: list[str]) -> list[dict[str, str]]:
    """
    Parse CSV, pick only columns present in target_columns (case-insensitively),
    and ignore any other columns. Skip empty rows.
    """
    reader = csv.DictReader(io.StringIO(csv_text))
    if not reader.fieldnames:
        raise ValueError("No headers found in CSV export.")

    # Build mapping from normalized column name to original CSV field name
    csv_fields_lower = {name.strip().lower(): name for name in reader.fieldnames if name}

    # Map each target column to its matching CSV field
    col_mapping: dict[str, str | None] = {}
    for target in target_columns:
        matching_csv_field = csv_fields_lower.get(target.strip().lower())
        col_mapping[target] = matching_csv_field

    result = []
    for row in reader:
        # Extract only target columns
        item = {}
        has_content = False
        for target in target_columns:
            csv_field = col_mapping[target]
            value = (row.get(csv_field) or "").strip() if csv_field else ""
            item[target] = value
            if value:
                has_content = True

        # Only include rows that have at least one non-empty value
        if has_content:
            result.append(item)

    return result


def format_json_like_template(data: list[dict[str, str]]) -> str:
    """
    Format JSON array with each object on a single line with '{ "k": "v", ... }',
    matching the exact style in vocab_datetime.json.
    """
    lines = ["[\n"]
    for i, item in enumerate(data):
        fields = [f'{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in item.items()]
        obj_str = "    { " + ", ".join(fields) + " }"
        if i < len(data) - 1:
            obj_str += ","
        lines.append(obj_str + "\n")
    lines.append("]\n")
    return "".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Convert Google Sheet vocabulary to JSON matching vocab_datetime.json."
    )
    parser.add_argument(
        "--url",
        default=DEFAULT_SHEET_URL,
        help=f"Google Sheet URL (default: {DEFAULT_SHEET_URL})",
    )
    parser.add_argument(
        "--template",
        default=DEFAULT_TEMPLATE_FILE,
        help=f"Path to template JSON file for picking columns (default: {DEFAULT_TEMPLATE_FILE})",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_FILE,
        help=f"Path to output JSON file (default: {DEFAULT_OUTPUT_FILE})",
    )
    args = parser.parse_args()

    # 1. Determine target columns from template
    print(f"Reading template from: {args.template}")
    target_columns = get_template_columns(args.template)
    print(f"Target columns to pick: {target_columns}")

    # 2. Build CSV export URL
    csv_url = convert_sheet_url_to_csv_url(args.url)
    print(f"Fetching CSV from: {csv_url}")

    # 3. Fetch CSV content
    csv_text = fetch_csv_content(csv_url)

    # 4. Process and filter rows
    vocab_items = process_sheet_data(csv_text, target_columns)
    print(f"Extracted {len(vocab_items)} vocabulary items (empty rows skipped).")

    # 5. Format and write JSON
    formatted_json = format_json_like_template(vocab_items)
    out_path = Path(args.output)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(formatted_json)

    print(f"Successfully saved to: {out_path.resolve()}")


if __name__ == "__main__":
    main()
