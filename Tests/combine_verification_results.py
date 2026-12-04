import csv
from pathlib import Path

results_dir = Path("Results")

files = [
    results_dir / "pg8000_verification_test_results.csv",
    results_dir / "psycopg2_verification_test_results.csv",
    results_dir / "pymysql_verification_test_results.csv",
]

output = results_dir / "additional_drivers_verification_summary.csv"

fields = [
    "driver", "version", "scenario", "certificate", "hostname",
    "expected_result", "observed_result", "exception",
    "tls_version", "cipher"
]

rows = []

for file in files:
    with file.open(newline="", encoding="utf-8-sig") as f:
        rows.extend(csv.DictReader(f))

def normalize(value):
    value = value.strip().lower()
    if value in ("accept", "accepted"):
        return "accepted"
    if value in ("reject", "rejected"):
        return "rejected"
    return value

matched = sum(
    normalize(r["expected_result"]) == normalize(r["observed_result"])
    for r in rows
)

with output.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print("Total observations:", len(rows))
print("Expected outcomes matched:", matched)
print("Expected outcomes mismatched:", len(rows) - matched)
print("Saved:", output)
