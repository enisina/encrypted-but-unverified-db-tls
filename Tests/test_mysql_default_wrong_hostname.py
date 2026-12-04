
import mysql.connector

print("MySQL defaults: testing incorrect hostname...")

try:
    connection = mysql.connector.connect(
        host="127.0.0.2",
        port=3307,
        database="testdb",
        user="tester",
        password="testpass",
        connection_timeout=5
    )

    cursor = connection.cursor()
    cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")

    print("Connection: SUCCESS")
    print("TLS details:", cursor.fetchone())

    cursor.close()
    connection.close()

except Exception as error:
    print("Connection: FAILED")
    print(type(error).__name__, error)
