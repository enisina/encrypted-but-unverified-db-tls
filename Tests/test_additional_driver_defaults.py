import psycopg2
import pg8000.dbapi
import pymysql


def test_psycopg2():
    print("\n=== Psycopg 2: untouched defaults ===")
    conn = None
    cur = None

    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            dbname="testdb",
            user="tester",
            password="testpass",
            connect_timeout=5
        )
        cur = conn.cursor()
        cur.execute("""
            SELECT ssl, version, cipher
            FROM pg_stat_ssl
            WHERE pid = pg_backend_pid()
        """)
        print("Connection: SUCCESS")
        print("TLS status:", cur.fetchone())

    except Exception as error:
        print("Connection: FAILED")
        print(type(error).__name__, error)

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def test_pg8000():
    print("\n=== pg8000: untouched defaults ===")
    conn = None
    cur = None

    try:
        conn = pg8000.dbapi.connect(
            host="localhost",
            port=5432,
            database="testdb",
            user="tester",
            password="testpass",
            timeout=5
        )
        cur = conn.cursor()
        cur.execute("""
            SELECT ssl, version, cipher
            FROM pg_stat_ssl
            WHERE pid = pg_backend_pid()
        """)
        print("Connection: SUCCESS")
        print("TLS status:", cur.fetchone())

    except Exception as error:
        print("Connection: FAILED")
        print(type(error).__name__, error)

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def test_pymysql():
    print("\n=== PyMySQL: untouched defaults ===")
    conn = None
    cur = None

    try:
        conn = pymysql.connect(
            host="localhost",
            port=3307,
            database="testdb",
            user="tester",
            password="testpass",
            connect_timeout=5
        )
        cur = conn.cursor()

        cur.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")
        print("TLS cipher:", cur.fetchone())

        cur.execute("SHOW SESSION STATUS LIKE 'Ssl_version'")
        print("TLS version:", cur.fetchone())

        print("Connection: SUCCESS")

    except Exception as error:
        print("Connection: FAILED")
        print(type(error).__name__, error)

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


test_psycopg2()
test_pg8000()
test_pymysql()
