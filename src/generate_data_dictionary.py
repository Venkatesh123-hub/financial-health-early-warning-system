
from pathlib import Path
import sqlite3
import csv
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DOCS = BASE / "docs"
DOCS.mkdir(exist_ok=True)

lines = [
    "# Project Data Dictionary",
    "",
    "## Financial Health & Early Warning System",
    "",
    "**Author:** Venkatesh Singamsetty",
    "",
    "## 1. Dataset Standards",
    "",
    "- Reporting currency: USD.",
    "- Historical analysis period: FY2021–FY2025.",
    "- Companies: Microsoft, Apple and Alphabet.",
    "- Missing values are not automatically replaced with zero.",
    "- Financial scores range from 0 to 100.",
    "- CSV data types are inferred, not enforced schemas.",
    "",
    "## 2. CSV Dataset Inventory",
    "",
    "| Dataset | Rows | Columns |",
    "|---|---:|---:|",
]

records = []
sections = []
errors = []

for path in sorted((BASE / "data").rglob("*.csv")):
    relative = path.relative_to(BASE).as_posix()

    try:
        df = pd.read_csv(path)

        lines.append(
            f"| [{relative}](../{relative}) "
            f"| {len(df)} | {len(df.columns)} |"
        )

        sections.extend([
            "",
            f"### {relative}",
            "",
            "| Column | Inferred Type | Missing Values |",
            "|---|---|---:|",
        ])

        for column in df.columns:
            dtype = str(df[column].dtype)
            missing = int(df[column].isna().sum())

            sections.append(
                f"| {column} | {dtype} | {missing} |"
            )

            records.append({
                "dataset": relative,
                "column": column,
                "inferred_type": dtype,
                "row_count": len(df),
                "missing_values": missing,
            })

    except Exception as exc:
        errors.append(f"{relative}: {type(exc).__name__}")

lines.extend(["", "## 3. CSV Column Dictionary"])
lines.extend(sections)

lines.extend(["", "## 4. SQLite Database Schema"])

db_path = BASE / "database" / "financial_health.db"

if db_path.exists():
    with sqlite3.connect(
        db_path.as_uri() + "?mode=ro", uri=True
    ) as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        ).fetchall()

        for (table,) in tables:
            quoted = '"' + table.replace('"', '""') + '"'

            count = conn.execute(
                f"SELECT COUNT(*) FROM {quoted}"
            ).fetchone()[0]

            lines.extend([
                "",
                f"### {table}",
                "",
                f"Records: {count}",
                "",
                "| Column | SQLite Type | Not Null | PK Position |",
                "|---|---|---|---:|",
            ])

            for col in conn.execute(
                f"PRAGMA table_info({quoted})"
            ):
                _, name, dtype, required, default, pk = col

                lines.append(
                    f"| {name} | {dtype} "
                    f"| {bool(required)} | {pk} |"
                )
else:
    errors.append("SQLite database not found.")

lines.extend([
    "",
    "## 5. Business Definitions and Methodology",
    "",
    "- [Financial Methodology](financial_methodology.md)",
    "- [KPI Data Dictionary](../data/kpi/kpi_data_dictionary.csv)",
    "- [System Architecture](system_architecture.md)",
    "- [SQL Schema](../sql/schema.sql)",
    "- [Stress Scenario Dictionary](../data/stress_testing/stress_scenario_dictionary.csv)",
    "- [Power BI Dataset Manifest](../data/powerbi/powerbi_dataset_manifest.csv)",
    "- [Power BI Relationships](../data/powerbi/powerbi_relationships.csv)",
    "- [Financial Data Quality Notes](../data/processed/financial_data_quality_notes.csv)",
    "- [Dashboard Gallery](dashboard_gallery.md)",
    "",
    "## 6. Limitations",
    "",
    "- CSV types are inferred from current dataset values.",
    "- Empty datasets may not provide reliable type inference.",
    "- Business definitions are maintained in the linked methodology and configuration resources.",
    "- Missing-value counts do not independently establish data quality.",
    "",
    "## 7. Generation Issues",
    "",
])

lines.extend(
    [f"- {error}" for error in errors]
    if errors else ["No generation errors."]
)

(DOCS / "data_dictionary.md").write_text(
    "\n".join(lines) + "\n",
    encoding="utf-8"
)

pd.DataFrame(records).to_csv(
    DOCS / "dataset_column_dictionary.csv",
    index=False
)

print("DATA DICTIONARY GENERATED")
print(f"Datasets: {len(set(r['dataset'] for r in records))}")
print(f"Column definitions: {len(records)}")
print(f"Generation errors: {len(errors)}")
print("Created: docs/data_dictionary.md")
print("Created: docs/dataset_column_dictionary.csv")

if errors:
    raise SystemExit(1)
