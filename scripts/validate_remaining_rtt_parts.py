"""Validate the other four NHS RTT part types across Apr 2022–Jul 2026.

Run from the project root:
    python scripts\validate_remaining_rtt_parts.py

Reads data/raw/*.zip without extraction; excludes August 2026.
Writes reports/data_quality/rtt_remaining_parts_validation.csv.
Does not alter original ZIP/CSV files.

Part_1A, Part_1B, Part_2A: 105 weekly bands + unknown starts = Total All.
Part_3: Total All contains non-negative integer starts; weekly bands and
        Total should be blank. Structural deviations are flagged for review.
Part_2 was validated separately by validate_rtt_months.py.
"""

from __future__ import annotations

import calendar
import re
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "reports" / "data_quality" / "rtt_remaining_parts_validation.csv"
PARTS = ("Part_1A", "Part_1B", "Part_2A", "Part_3")
START, END = "2022-04", "2026-07"
CHUNK_SIZE = 10_000
MONTH_RE = re.compile(r"Full-CSV-data-file-([A-Za-z]{3})(\d{2})(?!\d)", re.I)
MONTHS = {calendar.month_abbr[i].lower(): i for i in range(1, 13)}


def reporting_month(filename: str) -> str | None:
    match = MONTH_RE.search(filename)
    if not match:
        return None
    month = MONTHS.get(match.group(1).lower())
    if month is None:
        return None
    return f"{2000 + int(match.group(2)):04d}-{month:02d}"


def valid_nonnegative_integers(values: pd.Series) -> pd.Series:
    return values.notna() & values.ge(0) & values.mod(1).eq(0)


def initial_result(month: str, part: str) -> dict:
    return dict(
        month=month,
        rtt_part_type=part,
        records=0,
        invalid_total_all=0,
        invalid_weekly_or_unknown=0,
        total_mismatch_rows=0,
        unexpected_populated_weekly_rows=0,
        unexpected_populated_total_rows=0,
        period_mismatch_rows=0,
        status="REVIEW",
        note="",
    )


def validate_month(month: str, archive_path: Path) -> list[dict]:
    summary = {part: initial_result(month, part) for part in PARTS}
    yyyy, mm = map(int, month.split("-"))
    expected_period = f"RTT-{calendar.month_name[mm].upper()}-{yyyy}"

    with ZipFile(archive_path) as archive:
        csv_members = [
            name for name in archive.namelist()
            if name.lower().endswith(".csv") and not name.endswith("/")
        ]
        if len(csv_members) != 1:
            raise ValueError(f"Expected one CSV; found {len(csv_members)}")

        member = csv_members[0]
        with archive.open(member) as file:
            headers = list(pd.read_csv(file, nrows=0, encoding="utf-8-sig").columns)
        weekly_cols = [name for name in headers if name.startswith("Gt ")]
        wanted = [
            "Period", "RTT Part Type", "Treatment Function Code",
            "Commissioner Org Code", "Total", "Total All",
            "Patients with unknown clock start date",
        ] + weekly_cols
        missing = [name for name in wanted if name not in headers]
        if missing or len(weekly_cols) != 105:
            raise ValueError(f"Missing columns: {missing}; weekly bands: {len(weekly_cols)}")

        with archive.open(member) as file:
            chunks = pd.read_csv(
                file, usecols=wanted, dtype=str, keep_default_na=False,
                encoding="utf-8-sig", chunksize=CHUNK_SIZE,
            )
            for chunk in chunks:
                eligible = chunk.loc[
                    chunk["Treatment Function Code"].str.strip().ne("C_999")
                    & chunk["Commissioner Org Code"].str.strip().str.upper().ne("NONC")
                ]
                for part in PARTS:
                    rows = eligible.loc[eligible["RTT Part Type"].str.strip().eq(part)]
                    if rows.empty:
                        continue
                    result = summary[part]
                    result["records"] += len(rows)
                    result["period_mismatch_rows"] += int(
                        rows["Period"].str.strip().str.upper().ne(expected_period).sum()
                    )
                    total_text = rows["Total All"].str.strip()
                    total = pd.to_numeric(total_text, errors="coerce")
                    total_valid = valid_nonnegative_integers(total)
                    result["invalid_total_all"] += int((~total_valid).sum())

                    if part == "Part_3":
                        # For April 2022, Part_3 has no waiting-time distribution.
                        # Confirm this remains true before adopting a uniform rule.
                        result["unexpected_populated_weekly_rows"] += int(
                            rows[weekly_cols].apply(lambda col: col.str.strip().ne(""))
                            .any(axis=1).sum()
                        )
                        result["unexpected_populated_total_rows"] += int(
                            rows["Total"].str.strip().ne("").sum()
                        )
                    else:
                        weekly_text = rows[weekly_cols].apply(lambda c: c.str.strip())
                        weekly = weekly_text.replace("", "0").apply(
                            pd.to_numeric, errors="coerce"
                        )
                        weekly_valid = valid_nonnegative_integers(weekly).all(axis=1)
                        unknown_text = rows[
                            "Patients with unknown clock start date"
                        ].str.strip()
                        unknown = pd.to_numeric(
                            unknown_text.replace("", "0"), errors="coerce"
                        )
                        unknown_valid = valid_nonnegative_integers(unknown)
                        counts_valid = weekly_valid & unknown_valid
                        result["invalid_weekly_or_unknown"] += int((~counts_valid).sum())
                        comparable = total_valid & counts_valid
                        if comparable.any():
                            reconciled = weekly.loc[comparable].sum(axis=1).add(
                                unknown.loc[comparable]
                            ).eq(total.loc[comparable])
                            result["total_mismatch_rows"] += int((~reconciled).sum())

    for part, result in summary.items():
        blocking = (
            "invalid_total_all", "invalid_weekly_or_unknown",
            "total_mismatch_rows", "unexpected_populated_weekly_rows",
            "unexpected_populated_total_rows", "period_mismatch_rows",
        )
        if result["records"] and all(result[key] == 0 for key in blocking):
            result["status"] = "PASS"
        else:
            result["note"] = "Review non-zero check counts or missing part"
    return list(summary.values())


def main() -> None:
    if not RAW.is_dir():
        raise SystemExit(f"Data folder not found: {RAW}")
    expected_months = [str(p) for p in pd.period_range(START, END, freq="M")]
    by_month: dict[str, list[Path]] = {}
    unrecognised = []
    for file in sorted(RAW.glob("*.zip")):
        month = reporting_month(file.name)
        if month is None:
            unrecognised.append(file.name)
        else:
            by_month.setdefault(month, []).append(file)
    missing = [month for month in expected_months if month not in by_month]
    duplicate = [month for month in expected_months if len(by_month.get(month, [])) > 1]
    if missing or duplicate or unrecognised:
        raise SystemExit(
            f"Inventory review needed: missing={missing}; duplicates={duplicate}; "
            f"unrecognised={unrecognised}"
        )

    all_results = []
    for i, month in enumerate(expected_months, 1):
        try:
            month_results = validate_month(month, by_month[month][0])
        except Exception as exc:
            month_results = [initial_result(month, p) for p in PARTS]
            for result in month_results:
                result["status"] = "ERROR"
                result["note"] = f"{type(exc).__name__}: {exc}"
        all_results.extend(month_results)
        counts = pd.Series([r["status"] for r in month_results]).value_counts()
        concise = ", ".join(f"{status}={count}" for status, count in counts.items())
        print(f"{i:02d}/52  {month}  {concise}", flush=True)

    report = pd.DataFrame(all_results)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(OUT, index=False)
    print("\nValidation summary (month × RTT part type):")
    print(report["status"].value_counts().to_string())
    flagged = report.loc[report["status"] != "PASS"]
    print("\nPart types needing review:")
    if flagged.empty:
        print("None")
    else:
        print(flagged[["month", "rtt_part_type", "status", "note"]].to_string(index=False))
    print(f"\nReport saved: {OUT}")
    print("Original ZIP files were not modified.")


if __name__ == "__main__":
    main()
