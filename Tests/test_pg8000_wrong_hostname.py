import ssl
import socket
from pathlib import Path
import pg8000.dbapi

ROOT = Path(__file__).resolve().parents[1]
CA_FILE = ROOT / "Certificates" / "VerificationTest" / "ca.pem"

context = ssl.create_default_context(cafile=str(CA_FILE))
context.check_hostname = True
context.verify_mode = ssl.CERT_REQUIRED

# Redirect the TCP socket to localhost, without changing the TLS hostname.
original_create_connection = socket.create_connection

def redirected_connection(address, timeout=None, source_address=None, **kwargs):
    host, port = address
    if host == "wrong.example" and port == 55432:
        return original_create_connection(
            ("127.0.0.1", port),
            timeout=timeout,
            source_address=source_address,
            **kwargs
        )
    return original_create_connection(
        address,
        timeout=timeout,
        source_address=source_address,
        **kwargs
    )

connection = None

try:
    socket.create_connection = redirected_connection

    connection = pg8000.dbapi.connect(
        host="wrong.example",
        port=55432,
        database="testdb",
        user="tester",
        password="testpass",
        ssl_context=context,
        timeout=10,
    )

    print("UNEXPECTED: Connection succeeded.")
    cursor = connection.cursor()
    cursor.execute(
        "SELECT ssl, version, cipher "
        "FROM pg_stat_ssl WHERE pid = pg_backend_pid()"
    )
    print("TLS details:", cursor.fetchone())
    cursor.close()

except Exception as error:
    print("CONNECTION REJECTED")
    print("Exception:", type(error).__name__)
    print("Details:", error)

finally:
    socket.create_connection = original_create_connection
    if connection is not None:
        connection.close()
