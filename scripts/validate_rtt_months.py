"""Validate NHS England RTT Part_2 data across April 2022–July 2026.

Run from the NHS_RTT_thesis project root:
    python scripts\validate_rtt_months.py

Input:  data/raw/*.zip
Output: reports/data_quality/rtt_part2_validation.csv

Original source ZIPs are never changed. August 2026 is left out of the study.
"""

from __future__ import annotations

import calendar
import re
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
REPORT_DIR = PROJECT_ROOT / "reports" / "data_quality"
REPORT_PATH = REPORT_DIR / "rtt_part2_validation.csv"
START, END = "2022-04", "2026-07"
CHUNK_SIZE = 10_000

# Matches filenames such as Full-CSV-data-file-Apr22-revised-ZIP-4253.zip
FILE_MONTH = re.compile(r"Full-CSV-data-file-([A-Za-z]{3})(\d{2})(?!\d)", re.I)
MONTH_LOOKUP = {
    calendar.month_abbr[i].lower(): i for i in range(1, 13)
}


def month_from_filename(filename: str) -> str | None:
    match = FILE_MONTH.search(filename)
    if not match:
        return None
    abbreviation, year_suffix = match.groups()
    month_number = MONTH_LOOKUP.get(abbreviation.lower())
    if month_number is None:
        return None
    return f"{2000 + int(year_suffix):04d}-{month_number:02d}"


def inspect_one(month: str, zip_path: Path) -> dict:
    year, month_number = map(int, month.split("-"))
    expected_period = f"RTT-{calendar.month_name[month_number].upper()}-{year}"
    result = {
        "month": month,
        "zip_file": zip_path.name,
        "total_csv_rows": 0,
        "part2_eligible_rows": 0,
        "period_mismatch_rows": 0,
        "unexpected_weekly_values": 0,
        "invalid_total_all": 0,
        "invalid_unknown_clock_starts": 0,
        "weekly_sum_mismatch_rows": 0,
        "weekly_plus_unknown_mismatch_rows": 0,
        "status": "REVIEW",
        "note": "",
    }

    with ZipFile(zip_path) as archive:
        csv_members = [
            n for n in archive.namelist()
            if n.lower().endswith(".csv") and not n.endswith("/")
        ]
        if len(csv_members) != 1:
            result["note"] = f"Expected 1 CSV inside ZIP; found {len(csv_members)}"
            return result

        with archive.open(csv_members[0]) as csv_file:
            headers = list(pd.read_csv(csv_file, nrows=0, encoding="utf-8-sig").columns)
        weekly_cols = [c for c in headers if c.startswith("Gt ")]
        required = [
            "Period", "RTT Part Type", "Treatment Function Code",
            "Commissioner Org Code", "Total All",
            "Patients with unknown clock start date",
        ] + weekly_cols
        missing = [c for c in required if c not in headers]
        if missing or len(weekly_cols) != 105:
            result["note"] = (
                f"Missing columns: {missing}; weekly-band columns: {len(weekly_cols)}"
            )
            return result

        # Validate the specific 18-week band set rather than relying on column order.
        within18_cols = [
            f"Gt {i:02d} To {i + 1:02d} Weeks SUM 1" for i in range(18)
        ]
        if any(c not in weekly_cols for c in within18_cols):
            result["note"] = "Some of the first 18 weekly bands are missing"
            return result

        with archive.open(csv_members[0]) as csv_file:
            chunks = pd.read_csv(
                csv_file,
                usecols=required,
                dtype=str,
                keep_default_na=False,
                encoding="utf-8-sig",
                chunksize=CHUNK_SIZE,
            )
            for chunk in chunks:
                result["total_csv_rows"] += len(chunk)
                normalised_period = chunk["Period"].str.strip().str.upper()
                result["period_mismatch_rows"] += int(
                    normalised_period.ne(expected_period).sum()
                )

                eligible = chunk.loc[
                    chunk["RTT Part Type"].str.strip().eq("Part_2")
                    & chunk["Treatment Function Code"].str.strip().ne("C_999")
                    & chunk["Commissioner Org Code"].str.strip().str.upper().ne("NONC")
                ]
                result["part2_eligible_rows"] += len(eligible)
                if eligible.empty:
                    continue

                # Blank weekly cells behaved like zero in our April 2022 tests.
                # Validate that assumption for *each* study month before relying on it.
                weekly_text = eligible[weekly_cols].apply(lambda col: col.str.strip())
                weekly_num = weekly_text.replace("", "0").apply(
                    pd.to_numeric, errors="coerce"
                )
                unexpected = weekly_num.isna() & weekly_text.ne("")
                result["unexpected_weekly_values"] += int(unexpected.sum().sum())

                total_text = eligible["Total All"].str.strip()
                total_num = pd.to_numeric(total_text, errors="coerce")
                result["invalid_total_all"] += int(total_num.isna().sum())

                unknown_text = eligible[
                    "Patients with unknown clock start date"
                ].str.strip()
                unknown_num = pd.to_numeric(
                    unknown_text.replace("", "0"), errors="coerce"
                )
                result["invalid_unknown_clock_starts"] += int(
                    unknown_num.isna().sum()
                )

                weekly_sum = weekly_num.sum(axis=1, min_count=1)
                result["weekly_sum_mismatch_rows"] += int(
                    weekly_sum.ne(total_num).sum()
                )
                result["weekly_plus_unknown_mismatch_rows"] += int(
                    weekly_sum.add(unknown_num).ne(total_num).sum()
                )

    # The unknown-start total is tested separately because some source rows
    # may include pathways with an unknown clock-start date.
    blocking_checks = [
        "period_mismatch_rows", "unexpected_weekly_values",
        "invalid_total_all", "invalid_unknown_clock_starts",
        "weekly_plus_unknown_mismatch_rows",
    ]
    if all(result[key] == 0 for key in blocking_checks):
        result["status"] = "PASS"
    else:
        result["note"] = "Inspect flagged counts before choosing cleaning rules"
    return result


def main() -> None:
    if not RAW_DIR.is_dir():
        raise SystemExit(f"Cannot find raw data directory: {RAW_DIR}")

    expected = [str(period) for period in pd.period_range(START, END, freq="M")]
    zip_by_month: dict[str, list[Path]] = {}
    unidentified = []
    for path in sorted(RAW_DIR.glob("*.zip")):
        month = month_from_filename(path.name)
        if month is None:
            unidentified.append(path.name)
        else:
            zip_by_month.setdefault(month, []).append(path)

    missing = [month for month in expected if month not in zip_by_month]
    duplicates = {month: files for month, files in zip_by_month.items()
                  if month in expected and len(files) != 1}
    if missing or duplicates or unidentified:
        print("Missing study months:", missing)
        print("Duplicate study months:", {m: len(f) for m, f in duplicates.items()})
        print("Unrecognised filenames:", unidentified)
        raise SystemExit("Resolve the above file-inventory issues before running validation.")

    results = []
    for index, month in enumerate(expected, start=1):
        path = zip_by_month[month][0]
        try:
            result = inspect_one(month, path)
        except Exception as exc:
            result = {
                "month": month, "zip_file": path.name, "status": "ERROR",
                "note": f"{type(exc).__name__}: {exc}",
            }
        results.append(result)
        print(f"{index:02d}/52  {month}  {result['status']}", flush=True)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report = pd.DataFrame(results)
    report.to_csv(REPORT_PATH, index=False)
    print("\nSummary:")
    print(report["status"].value_counts().to_string())
    print("\nSaved validation report:", REPORT_PATH)
    print("\nMonths needing review:")
    flagged = report[report["status"] != "PASS"]
    print("None" if flagged.empty else flagged[["month", "status", "note"]].to_string(index=False))
    print("\nOriginal ZIP files were not modified.")


if __name__ == "__main__":
    main()
