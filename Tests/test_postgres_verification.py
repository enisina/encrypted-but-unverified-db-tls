
from pathlib import Path
import psycopg

# Find the project's CA certificate
project_folder = Path(__file__).resolve().parent.parent
ca_file = project_folder / "Certificates" / "ca.pem"

print("Testing PostgreSQL with certificate verification...")
print("CA certificate:", ca_file)

try:
    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="testdb",
        user="tester",
        password="testpass",
        sslmode="verify-full",
        sslrootcert=str(ca_file)
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT ssl, version, cipher
                FROM pg_stat_ssl
                WHERE pid = pg_backend_pid()
            """)
            print("Connection successful!")
            print("TLS details:", cursor.fetchone())

except Exception as error:
    print("Connection failed:")
    print(type(error).__name__, error)
