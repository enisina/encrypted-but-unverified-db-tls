import pymysql

conn = None
cur = None

try:
    conn = pymysql.connect(
        host="127.0.0.1",
        port=3307,
        database="testdb",
        user="tester",
        password="testpass",
        connect_timeout=10
    )

    cur = conn.cursor()

    cur.execute("SELECT VERSION()")
    print("MySQL:", cur.fetchone()[0])

    cur.execute("SHOW STATUS LIKE 'Ssl_cipher'")
    print("TLS cipher:", cur.fetchone())

    cur.execute("SELECT COUNT(*) FROM customers")
    print("Customers:", cur.fetchone()[0])

    cur.execute("SELECT COUNT(*) FROM orders")
    print("Orders:", cur.fetchone()[0])

    print("RESULT: PyMySQL connection successful")

except Exception as exc:
    print("RESULT: PyMySQL connection failed")
    print(type(exc).__name__ + ":", exc)

finally:
    if cur is not None:
        cur.close()
    if conn is not None:
        conn.close()
