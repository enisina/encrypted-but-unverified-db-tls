
import psycopg

print("PostgreSQL defaults: testing incorrect hostname...")

try:
    with psycopg.connect(
        host="wrong.example",
        hostaddr="127.0.0.1",
        port=5432,
        dbname="testdb",
        user="tester",
        password="testpass",
        connect_timeout=5
    ) as connection:

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT ssl, version, cipher
                FROM pg_stat_ssl
                WHERE pid = pg_backend_pid()
            """)

            print("Connection: SUCCESS")
            print("TLS details:", cursor.fetchone())

except Exception as error:
    print("Connection: FAILED")
    print(type(error).__name__, error)
