
from pathlib import Path
import psycopg

project_folder = Path(__file__).resolve().parent.parent
ca_file = project_folder / "Certificates" / "ca.pem"

print("Testing PostgreSQL with an incorrect hostname...")

try:
    with psycopg.connect(
        host="wrong.example",
        hostaddr="127.0.0.1",
        port=5432,
        dbname="testdb",
        user="tester",
        password="testpass",
        sslmode="verify-full",
        sslrootcert=str(ca_file),
        connect_timeout=5
    ) as connection:
        print("UNEXPECTED: Connection succeeded!")
        print("Hostname verification may not have worked.")

except Exception as error:
    print("EXPECTED: Connection rejected.")
    print("Error type:", type(error).__name__)
    print("Error details:", error)
