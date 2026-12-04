
from pathlib import Path
import mysql.connector

project_folder = Path(__file__).resolve().parent.parent
ca_file = project_folder / "Certificates" / "ca.pem"

print("Testing MySQL with certificate verification...")

try:
    connection = mysql.connector.connect(
        host="localhost",
        port=3307,
        database="testdb",
        user="tester",
        password="testpass",
        ssl_ca=str(ca_file),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    cursor = connection.cursor()
    cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")

    print("Connection successful!")
    print("TLS details:", cursor.fetchone())

    cursor.close()
    connection.close()

except Exception as error:
    print("Connection failed:")
    print("Error type:", type(error).__name__)
    print("Error details:", error)
