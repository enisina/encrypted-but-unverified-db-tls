
from pathlib import Path
import mysql.connector

project_folder = Path(__file__).resolve().parent.parent
ca_file = project_folder / "Certificates" / "ca.pem"

print("Testing MySQL with an incorrect hostname/IP...")

try:
    connection = mysql.connector.connect(
        host="127.0.0.2",
        port=3307,
        database="testdb",
        user="tester",
        password="testpass",
        ssl_ca=str(ca_file),
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        connection_timeout=5
    )

    print("UNEXPECTED: Connection succeeded!")
    connection.close()

except Exception as error:
    print("Connection failed.")
    print("Error type:", type(error).__name__)
    print("Error details:", error)
