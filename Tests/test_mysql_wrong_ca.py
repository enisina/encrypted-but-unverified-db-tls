
from pathlib import Path
import mysql.connector

project_folder = Path(__file__).resolve().parent.parent
wrong_ca = project_folder / "Certificates" / "server.pem"

print("Testing MySQL with an incorrect CA certificate...")

try:
    connection = mysql.connector.connect(
        host="localhost",
        port=3307,
        database="testdb",
        user="tester",
        password="testpass",
        ssl_ca=str(wrong_ca),
        ssl_verify_cert=True,
        ssl_verify_identity=False,
        connection_timeout=5
    )

    print("UNEXPECTED: Connection succeeded!")
    connection.close()

except Exception as error:
    print("EXPECTED: Certificate verification rejected.")
    print("Error type:", type(error).__name__)
    print("Error details:", error)
