import psycopg2

conn = None

try:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        dbname="testdb",
        user="tester",
        password="testpass",
        connect_timeout=10
    )

    with conn.cursor() as cur:
        cur.execute("SELECT version()")
        print("PostgreSQL:", cur.fetchone()[0])

        cur.execute("SHOW ssl")
        print("SSL enabled:", cur.fetchone()[0])

        cur.execute("""
            SELECT ssl, version, cipher
            FROM pg_stat_ssl
            WHERE pid = pg_backend_pid()
        """)
        print("TLS connection:", cur.fetchone())

        cur.execute("SELECT COUNT(*) FROM customers")
        print("Customers:", cur.fetchone()[0])

        cur.execute("SELECT COUNT(*) FROM orders")
        print("Orders:", cur.fetchone()[0])

    print("RESULT: Psycopg 2 connection successful")

except Exception as exc:
    print("RESULT: Psycopg 2 connection failed")
    print(type(exc).__name__ + ":", exc)

finally:
    if conn is not None:
        conn.close()
