
import psycopg
import mysql.connector

print("Testing PostgreSQL connection...")

try:
    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname="testdb",
        user="tester",
        password="testpass",
        sslmode="require"
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            print("PostgreSQL connected:", cursor.fetchone()[0])

            cursor.execute("""
                SELECT ssl, version, cipher
                FROM pg_stat_ssl
                WHERE pid = pg_backend_pid()
            """)
            print("PostgreSQL TLS details:", cursor.fetchone())

except Exception as error:
    print("PostgreSQL connection failed:")
    print(type(error).__name__, error)


print("\nTesting MySQL connection...")

try:
    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=3307,
        database="testdb",
        user="tester",
        password="testpass",
        ssl_disabled=False
    )

    cursor = connection.cursor()
    cursor.execute("SELECT DATABASE()")
    print("MySQL connected:", cursor.fetchone()[0])

    cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")
    print("MySQL TLS details:", cursor.fetchone())

    cursor.close()
    connection.close()

except Exception as error:
    print("MySQL connection failed:")
    print(type(error).__name__, error)
