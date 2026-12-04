import csv
import socket
from pathlib import Path
from importlib.metadata import version
import pymysql

ROOT = Path(__file__).resolve().parents[1]
CA_FILE = ROOT / "Certificates" / "VerificationTest" / "ca.pem"
OUTPUT = ROOT / "Results" / "pymysql_verification_test_results.csv"

driver_version = version("PyMySQL")
results = []

scenarios = [
    ("M1", 3307, "localhost", "Original MySQL; untrusted test CA", "Reject"),
    ("M2", 33307, "localhost", "Trusted verification-test CA", "Accept"),
    ("M3", 33307, "wrong.example", "Trusted CA; wrong hostname", "Reject"),
]

original_create_connection = socket.create_connection

for scenario, port, hostname, certificate, expected in scenarios:
    connection = None
    exception_name = "None"
    tls_version = ""
    cipher = ""

    try:
        if scenario == "M3":
            def route_wrong_hostname(address, *args, **kwargs):
                host, target_port = address
                if host == "wrong.example":
                    return original_create_connection(
                        ("127.0.0.1", target_port), *args, **kwargs
                    )
                return original_create_connection(address, *args, **kwargs)

            socket.create_connection = route_wrong_hostname

        connection = pymysql.connect(
            host=hostname,
            port=port,
            user="tester",
            password="testpass",
            database="testdb",
            connect_timeout=10,
            ssl_ca=str(CA_FILE),
            ssl_verify_cert=True,
            ssl_verify_identity=True,
        )

        with connection.cursor() as cursor:
            cursor.execute("SHOW STATUS LIKE 'Ssl_version'")
            tls_version = cursor.fetchone()[1]
            cursor.execute("SHOW STATUS LIKE 'Ssl_cipher'")
            cipher = cursor.fetchone()[1]

        observed = "Accepted"

    except Exception as exc:
        observed = "Rejected"
        exception_name = type(exc).__name__
        print(f"{scenario}: {exception_name}: {exc}")

    finally:
        socket.create_connection = original_create_connection
        if connection is not None:
            connection.close()

    results.append({
        "driver": "PyMySQL",
        "version": driver_version,
        "scenario": scenario,
        "certificate": certificate,
        "hostname": hostname,
        "expected_result": expected,
        "observed_result": observed,
        "exception": exception_name,
        "tls_version": tls_version,
        "cipher": cipher,
    })

    print(
        f"{scenario}: expected={expected}, observed={observed}, "
        f"TLS={tls_version or 'N/A'}, cipher={cipher or 'N/A'}"
    )

with OUTPUT.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nPyMySQL metadata version: {driver_version}")
print(f"Module version string: {pymysql.__version__}")
print(f"Results saved to: {OUTPUT}")
