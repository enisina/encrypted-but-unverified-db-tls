import ssl
from pathlib import Path
import pg8000.dbapi

ROOT = Path(__file__).resolve().parents[1]
CA_FILE = ROOT / "Certificates" / "VerificationTest" / "ca.pem"

print("pg8000 version:", __import__("importlib.metadata").metadata.version("pg8000"))
print("CA file:", CA_FILE)
print("CA file exists:", CA_FILE.exists())

# Require a trusted certificate and verify the server hostname.
context = ssl.create_default_context(cafile=str(CA_FILE))
context.check_hostname = True
context.verify_mode = ssl.CERT_REQUIRED

print("Hostname verification:", context.check_hostname)
print("Certificate verification:", context.verify_mode == ssl.CERT_REQUIRED)

connection = None
try:
    connection = pg8000.dbapi.connect(
        host="localhost",
        port=55432,
        database="testdb",
        user="tester",
        password="testpass",
        ssl_context=context,
        timeout=10,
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

    print("\nCONNECTION SUCCESSFUL")
    print("Database:", result[0])
    print("TLS enabled:", result[1])
    print("TLS version:", result[2])
    print("Cipher:", result[3])

    cursor.close()

except Exception as error:
    print("\nCONNECTION FAILED")
    print(type(error).__name__ + ":", error)
    raise

finally:
    if connection is not None:
        connection.close()
