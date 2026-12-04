import ssl
from pathlib import Path
import pg8000.dbapi

ROOT = Path(__file__).resolve().parents[1]
CA_FILE = ROOT / "Certificates" / "VerificationTest" / "ca.pem"

context = ssl.create_default_context(cafile=str(CA_FILE))
context.check_hostname = True
context.verify_mode = ssl.CERT_REQUIRED

connection = None

try:
    connection = pg8000.dbapi.connect(
        host="localhost",
        port=55433,
        database="testdb",
        user="tester",
        password="testpass",
        ssl_context=context,
        timeout=10,
    )

    print("UNEXPECTED: Connection succeeded.")
    cursor = connection.cursor()
    cursor.execute("SELECT ssl, version, cipher FROM pg_stat_ssl WHERE pid = pg_backend_pid()")
    print("TLS details:", cursor.fetchone())
    cursor.close()

except Exception as error:
    print("CONNECTION REJECTED")
    print("Exception:", type(error).__name__)
    print("Details:", error)

finally:
    if connection is not None:
        connection.close()
