import csv
import ssl
from datetime import datetime, timezone
from pathlib import Path

import psycopg2
import pg8000.dbapi

ROOT = Path(__file__).resolve().parent.parent
CA_FILE = ROOT / "Certificates" / "ca.pem"
OUTPUT = ROOT / "Results" / "additional_drivers_m0_postgres_20261122_2301.csv"

def connect_psycopg2(mode):
    args = {
        "host": "localhost",
        "port": 55434,
        "dbname": "testdb",
        "user": "tester",
        "password": "testpass",
        "connect_timeout": 5,
    }
    if mode == "verified":
        args.update(sslmode="verify-full", sslrootcert=str(CA_FILE))
    return psycopg2.connect(**args)

def connect_pg8000(mode):
    args = {
        "host": "localhost",
        "port": 55434,
        "database": "testdb",
        "user": "tester",
        "password": "testpass",
        "timeout": 5,
    }
    if mode == "verified":
        args["ssl_context"] = ssl.create_default_context(cafile=str(CA_FILE))
    return pg8000.dbapi.connect(**args)

def is_tls_specific(message):
    message = message.lower()
    indicators = (
        "server does not support ssl",
        "ssl is not enabled",
        "ssl is required",
        "does not support ssl",
        "ssl connection is required",
        "no encryption",
        "server refused ssl",
    )
    return any(item in message for item in indicators)

drivers = {
    "psycopg2": connect_psycopg2,
    "pg8000": connect_pg8000,
}

fields = [
    "timestamp_utc", "driver", "driver_version", "mode", "trial",
    "connection_accepted", "tls_enabled", "tls_version", "tls_cipher",
    "tls_specific_failure", "expected_rejection", "exception_type",
    "exception_message",
]

with OUTPUT.open("x", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    file.flush()

    for driver_name, connect in drivers.items():
        if driver_name == "psycopg2":
            import psycopg2 as module
        else:
            import pg8000 as module
        version = getattr(module, "__version__", "unknown")

        for mode in ("default", "verified"):
            for trial in range(1, 6):
                conn = None
                row = {
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                    "driver": driver_name,
                    "driver_version": version,
                    "mode": mode,
                    "trial": trial,
                    "connection_accepted": False,
                    "tls_enabled": "",
                    "tls_version": "",
                    "tls_cipher": "",
                    "tls_specific_failure": False,
                    "expected_rejection": False,
                    "exception_type": "",
                    "exception_message": "",
                }
                try:
                    conn = connect(mode)
                    row["connection_accepted"] = True
                    cur = conn.cursor()
                    cur.execute(
                        "SELECT ssl, version, cipher "
                        "FROM pg_stat_ssl WHERE pid = pg_backend_pid()"
                    )
                    result = cur.fetchone()
                    if result is not None:
                        row["tls_enabled"] = result[0]
                        row["tls_version"] = result[1] or ""
                        row["tls_cipher"] = result[2] or ""
                    cur.close()
                except Exception as exc:
                    message = str(exc)
                    row["exception_type"] = type(exc).__name__
                    row["exception_message"] = message
                    row["tls_specific_failure"] = is_tls_specific(message)
                    row["expected_rejection"] = (
                        mode == "verified" and row["tls_specific_failure"]
                    )
                finally:
                    if conn is not None:
                        conn.close()

                writer.writerow(row)
                file.flush()
                print(
                    driver_name, mode, "trial", trial,
                    "accepted=" + str(row["connection_accepted"]),
                    "tls=" + str(row["tls_enabled"]),
                    "tls_specific_failure=" + str(row["tls_specific_failure"]),
                )

print("CSV saved:", OUTPUT)
