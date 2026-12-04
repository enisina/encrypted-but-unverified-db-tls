import pg8000.dbapi

conn = None
cur = None

try:
    conn = pg8000.dbapi.connect(
        host="localhost",
        port=5432,
        database="testdb",
        user="tester",
        password="testpass",
        timeout=10
    )

    cur = conn.cursor()

    cur.execute("SELECT version()")
    print("PostgreSQL:", cur.fetchone()[0])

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

    print("RESULT: pg8000 connection successful")

except Exception as exc:
    print("RESULT: pg8000 connection failed")
    print(type(exc).__name__ + ":", exc)

finally:
    if cur is not None:
        cur.close()
    if conn is not None:
        conn.close()
