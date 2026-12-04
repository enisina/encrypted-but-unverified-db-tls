import csv
from pathlib import Path
from collections import defaultdict

source = Path("Results/tls_matrix_results.csv")
output = Path("Results/rq1_m0_plaintext_results.csv")

groups = defaultdict(list)

with source.open("r", encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        if row["mode"] == "M0":
            key = (row["driver"], row["configuration"])
            groups[key].append(row)

fields = [
    "driver", "configuration", "observations",
    "successful_connections", "tls_enabled_connections",
    "plaintext_connections", "failed_connections"
]

results = []

for (driver, configuration), rows in sorted(groups.items()):
    results.append({
        "driver": driver,
        "configuration": configuration,
        "observations": len(rows),
        "successful_connections": sum(
            r["connection_success"].strip().upper() == "YES"
            for r in rows
        ),
        "tls_enabled_connections": sum(
            r["tls_enabled"].strip().upper() == "YES"
            for r in rows
        ),
        "plaintext_connections": sum(
            r["connection_success"].strip().upper() == "YES"
            and r["tls_enabled"].strip().upper() == "NO"
            for r in rows
        ),
        "failed_connections": sum(
            r["connection_success"].strip().upper() != "YES"
            for r in rows
        ),
    })

with output.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("Saved:", output)
for row in results:
    print(row)
