import csv
from datetime import datetime
from pathlib import Path

import psycopg
import mysql.connector

PROJECT = Path(__file__).resolve().parent.parent
CA_FILE = PROJECT / "Certificates" / "ca.pem"
OUTPUT = PROJECT / "Results" / "m0_isolated_tls_matrix_retry_results_20261121.csv"

TRIALS = 5
USER = "tester"
PASSWORD = "testpass"
DATABASE = "testdb"

FIELDS = [
    "timestamp", "mode", "driver", "configuration", "trial",
    "connection_success", "tls_enabled", "tls_version", "cipher",
    "error_type", "error_message", "hostname_test_method"
]

if OUTPUT.exists():
    raise SystemExit(f"STOP: Output already exists; refusing to overwrite: {OUTPUT}")

if not CA_FILE.exists():
    raise SystemExit(f"STOP: CA certificate not found: {CA_FILE}")

def base_row(driver, configuration, trial):
    return {
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "mode": "M0",
        "driver": driver,
        "configuration": configuration,
        "trial": trial,
        "connection_success": "NO",
        "tls_enabled": "",
        "tls_version": "",
        "cipher": "",
        "error_type": "",
        "error_message": "",
        "hostname_test_method": "localhost; isolated TLS-disabled server"
    }

def test_postgres(configuration, trial):
    row = base_row("Psycopg 3.3.9", configuration, trial)
    connection = None
    try:
        params = {
            "host": "localhost",
            "port": 55434,
            "dbname": DATABASE,
            "user": USER,
            "password": PASSWORD,
            "connect_timeout": 5,
        }
        if configuration == "verified":
            params["sslmode"] = "verify-full"
            params["sslrootcert"] = str(CA_FILE)

        connection = psycopg.connect(**params)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ssl, version, cipher FROM pg_stat_ssl "
                "WHERE pid = pg_backend_pid()"
            )
            result = cursor.fetchone()

        row["connection_success"] = "YES"
        if result:
            row["tls_enabled"] = "YES" if result[0] else "NO"
            row["tls_version"] = result[1] or ""
            row["cipher"] = result[2] or ""
    except Exception as error:
        row["error_type"] = type(error).__name__
        row["error_message"] = str(error)
    finally:
        if connection is not None:
            connection.close()
    return row


def test_mysql(configuration, trial):
    row = base_row("MySQL Connector/Python 26.10.0", configuration, trial)
    connection = None
    cursor = None
    try:
        params = {
            "host": "localhost",
            "port": 33309,
            "database": DATABASE,
            "user": "m0_tester",
            "password": "m0_testpass",
            "connection_timeout": 5,
        }
        if configuration == "verified":
            params["ssl_ca"] = str(CA_FILE)
            params["ssl_verify_cert"] = True
            params["ssl_verify_identity"] = True

        connection = mysql.connector.connect(**params)
        cursor = connection.cursor()
        cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")
        cipher_result = cursor.fetchone()
        cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_version'")
        version_result = cursor.fetchone()

        cipher = cipher_result[1] if cipher_result else ""
        version = version_result[1] if version_result else ""

        row["connection_success"] = "YES"
        row["tls_enabled"] = "YES" if cipher else "NO"
        row["tls_version"] = version or ""
        row["cipher"] = cipher or ""
    except Exception as error:
        row["error_type"] = type(error).__name__
        row["error_message"] = str(error)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()
    return row


OUTPUT.parent.mkdir(parents=True, exist_ok=True)

print("M0 isolated-server test")
print("PostgreSQL target: localhost:55434")
print("MySQL target: localhost:33309")
print("Trials per driver/configuration:", TRIALS)
print("Output:", OUTPUT)
print()
print("Both isolated servers must remain configured with TLS disabled.")
confirmation = input("Type M0 to confirm: ").strip().upper()
if confirmation != "M0":
    raise SystemExit("Confirmation did not match. No tests were run.")

# Exclusive creation prevents accidental overwriting.
with OUTPUT.open("x", newline="", encoding="utf-8") as csv_file:
    writer = csv.DictWriter(csv_file, fieldnames=FIELDS)
    writer.writeheader()
    csv_file.flush()

    for configuration in ("default", "verified"):
        for trial in range(1, TRIALS + 1):
            for test in (test_postgres, test_mysql):
                result = test(configuration, trial)
                writer.writerow(result)
                csv_file.flush()
                print(
                    result["driver"], configuration, trial,
                    "success=" + result["connection_success"],
                    "TLS=" + str(result["tls_enabled"]),
                    "error=" + str(result["error_type"]),
                    flush=True
                )

print()
print("Completed. New observations:", TRIALS * 2 * 2)
print("Saved:", OUTPUT)
