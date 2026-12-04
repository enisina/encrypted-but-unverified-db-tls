import csv
from pathlib import Path
from collections import defaultdict

RESULTS = Path("Results")

def read_csv(filename):
    with (RESULTS / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))

def write_csv(filename, rows, fields):
    with (RESULTS / filename).open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def is_yes(value):
    return str(value).strip().lower() in ("yes", "true", "1", "accepted")

def normalize(value):
    value = str(value).strip().lower()
    if value in ("yes", "accepted", "accept"):
        return "Accepted"
    if value in ("no", "rejected", "reject"):
        return "Rejected"
    return value

descriptions = {
    "M1": "Untrusted self-signed certificate, correct hostname",
    "M2": "Trusted test CA, correct hostname",
    "M3": "Trusted test CA, incorrect hostname",
}

# ---------------------------------------------------------
# TABLE 1: Untouched/default TLS behavior
# ---------------------------------------------------------

groups = defaultdict(list)

original = read_csv("tls_matrix_results.csv")

for row in original:
    if row["configuration"].strip().lower() != "default":
        continue
    scenario = row["mode"].strip()
    if scenario not in descriptions:
        continue

    groups[(row["driver"], scenario)].append({
        "accepted": is_yes(row["connection_success"]),
        "tls": is_yes(row["tls_enabled"]),
        "tls_version": row["tls_version"].strip(),
        "cipher": row["cipher"].strip(),
    })

additional = read_csv("additional_drivers_default_matrix.csv")

version_map = {
    "psycopg2": "2.9.13",
    "pg8000": "1.31.6",
    "PyMySQL": "1.2.4",
}

for row in additional:
    driver = row["driver"].strip()
    scenario = row["scenario"].strip()
    if scenario not in descriptions:
        continue

    groups[(driver, scenario)].append({
        "accepted": normalize(row["observed_result"]) == "Accepted",
        "tls": bool(row["tls_version"].strip()),
        "tls_version": row["tls_version"].strip(),
        "cipher": row["cipher"].strip(),
    })

default_rows = []

for (driver, scenario), observations in sorted(groups.items()):
    accepted = sum(x["accepted"] for x in observations)
    tls_count = sum(x["tls"] for x in observations)

    versions = sorted(set(
        x["tls_version"] for x in observations if x["tls_version"]
    ))
    ciphers = sorted(set(
        x["cipher"] for x in observations if x["cipher"]
    ))

    version = version_map.get(driver, "")
    if not version:
        version = driver.rsplit(" ", 1)[-1]

    default_rows.append({
        "driver": driver,
        "version": version,
        "scenario": scenario,
        "description": descriptions[scenario],
        "observations": len(observations),
        "accepted": accepted,
        "rejected": len(observations) - accepted,
        "tls_connections": tls_count,
        "tls_versions": "; ".join(versions),
        "ciphers": "; ".join(ciphers),
    })

default_fields = [
    "driver", "version", "scenario", "description",
    "observations", "accepted", "rejected",
    "tls_connections", "tls_versions", "ciphers"
]

write_csv("rq1_five_driver_default_comparison.csv",
          default_rows, default_fields)

# ---------------------------------------------------------
# TABLE 2: Explicit TLS verification behavior
# ---------------------------------------------------------

verification_groups = defaultdict(list)

# Original two drivers: use the verified configuration.
for row in original:
    if row["configuration"].strip().lower() != "verified":
        continue

    scenario = row["mode"].strip()
    if scenario not in descriptions:
        continue

    verification_groups[(row["driver"], scenario)].append(
        normalize(row["connection_success"])
    )

# Additional three drivers: use their explicit verification summary.
extra_verified = read_csv(
    "additional_drivers_verification_summary.csv"
)

for row in extra_verified:
    scenario = row["scenario"].strip()
    if scenario not in descriptions:
        continue

    verification_groups[(row["driver"], scenario)].append(
        normalize(row["observed_result"])
    )

verification_rows = []

for (driver, scenario), outcomes in sorted(verification_groups.items()):
    accepted = outcomes.count("Accepted")
    rejected = outcomes.count("Rejected")

    version = version_map.get(driver, "")
    if not version:
        version = driver.rsplit(" ", 1)[-1]

    verification_rows.append({
        "driver": driver,
        "version": version,
        "scenario": scenario,
        "description": descriptions[scenario],
        "observations": len(outcomes),
        "accepted": accepted,
        "rejected": rejected,
    })

verification_fields = [
    "driver", "version", "scenario", "description",
    "observations", "accepted", "rejected"
]

write_csv("rq1_five_driver_verified_comparison.csv",
          verification_rows, verification_fields)

print("Consolidation complete.")
print()
print("DEFAULT TLS COMPARISON")
for row in default_rows:
    print(
        f'{row["driver"]:<32} {row["scenario"]} '
        f'n={row["observations"]} '
        f'accepted={row["accepted"]} '
        f'rejected={row["rejected"]} '
        f'TLS={row["tls_connections"]}'
    )

print()
print("EXPLICIT VERIFICATION COMPARISON")
for row in verification_rows:
    print(
        f'{row["driver"]:<32} {row["scenario"]} '
        f'n={row["observations"]} '
        f'accepted={row["accepted"]} '
        f'rejected={row["rejected"]}'
    )

print()
print("Saved:")
print("Results/rq1_five_driver_default_comparison.csv")
print("Results/rq1_five_driver_verified_comparison.csv")
