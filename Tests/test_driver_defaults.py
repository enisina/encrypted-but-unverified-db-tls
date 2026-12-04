
import psycopg
import mysql.connector


def test_postgresql():
    print("\n=== PostgreSQL: untouched driver defaults ===")

    try:
        with psycopg.connect(
            host="localhost",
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
                result = cursor.fetchone()
                print("Connection: SUCCESS")
                print("TLS status:", result)

    except Exception as error:
        print("Connection: FAILED")
        print(type(error).__name__, error)


def test_mysql():
    print("\n=== MySQL: untouched driver defaults ===")

    try:
        connection = mysql.connector.connect(
            host="localhost",
            port=3307,
            database="testdb",
            user="tester",
            password="testpass",
            connection_timeout=5
        )

        cursor = connection.cursor()
        cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")

        print("Connection: SUCCESS")
        print("TLS status:", cursor.fetchone())

        cursor.close()
        connection.close()

    except Exception as error:
        print("Connection: FAILED")
        print(type(error).__name__, error)


test_postgresql()
test_mysql()
