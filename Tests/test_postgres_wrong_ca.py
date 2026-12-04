
from pathlib import Path
import psycopg

project_folder = Path(__file__).resolve().parent.parent
wrong_ca = project_folder / "Certificates" / "server.pem"

print("Testing PostgreSQL with an incorrect CA certificate...")

try:
    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="testdb",
        user="tester",
        password="testpass",
        sslmode="verify-ca",
        sslrootcert=str(wrong_ca),
        connect_timeout=5
    ) as connection:
        print("UNEXPECTED: Connection succeeded!")

except Exception as error:
    print("EXPECTED: Certificate verification rejected.")
    print("Error type:", type(error).__name__)
    print("Error details:", error)
