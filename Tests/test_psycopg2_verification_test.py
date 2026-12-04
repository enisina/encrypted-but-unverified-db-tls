import psycopg2
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CA_FILE = ROOT / "Certificates" / "VerificationTest" / "ca.pem"

SCENARIOS = [
    {
        "name": "M1 - Untrusted certificate",
        "host": "localhost",
        "port": 55433,
        "expected": "REJECT",
    },
    {
        "name": "M2 - Trusted certificate, correct hostname",
        "host": "localhost",
        "port": 55432,
        "expected": "ACCEPT",
    },
    {
        "name": "M3 - Trusted certificate, incorrect hostname",
        "host": "wrong.example",
        "port": 55432,
        "expected": "REJECT",
    },
]

print("Psycopg2 version:", psycopg2.__version__)
print("CA file:", CA_FILE)
print()

for scenario in SCENARIOS:
    print("=" * 65)
    print(scenario["name"])

    connection = None

    try:
        connection = psycopg2.connect(
            host=scenario["host"],
            hostaddr="127.0.0.1",
            port=scenario["port"],
            database="testdb",
            user="tester",
            password="testpass",
            sslmode="verify-full",
            sslrootcert=str(CA_FILE),
            connect_timeout=10,
        )

        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                current_database(),
                ssl,
                version,
                cipher
            FROM pg_stat_ssl
            WHERE pid = pg_backend_pid()
        """)
        result = cursor.fetchone()

        print("OBSERVED: ACCEPTED")
        print("Database:", result[0])
        print("TLS enabled:", result[1])
        print("TLS version:", result[2])
        print("Cipher:", result[3])
        cursor.close()

    except Exception as error:
        print("OBSERVED: REJECTED")
        print("Exception:", type(error).__name__)
        print("Details:", error)

    finally:
        if connection is not None:
            connection.close()

