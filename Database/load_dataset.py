import csv
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import mysql.connector
import psycopg

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
CERT_FILE = PROJECT_DIR / "Certificates" / "ca.pem"
BATCH_SIZE = 1000

def read_customers():
    with (BASE_DIR / "customers.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)
        return [
            (
                int(row["customer_id"]),
                row["full_name"],
                row["email"],
                row["city"],
            )
            for row in reader
        ]

def read_orders():
    with (BASE_DIR / "orders.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)
        return [
            (
                int(row["order_id"]),
                int(row["customer_id"]),
                datetime.strptime(
                    row["order_date"], "%Y-%m-%d %H:%M:%S"
                ),
                Decimal(row["amount"]),
                row["status"],
            )
            for row in reader
        ]

def insert_batches(cursor, sql, rows, label):
    total = len(rows)

    for start in range(0, total, BATCH_SIZE):
        batch = rows[start:start + BATCH_SIZE]
        cursor.executemany(sql, batch)
        completed = min(start + BATCH_SIZE, total)
        print(f"{label}: {completed:,}/{total:,} inserted")

def main():
    if not CERT_FILE.exists():
        raise FileNotFoundError(f"CA certificate not found: {CERT_FILE}")

    customers = read_customers()
    orders = read_orders()

    print(f"CSV records loaded: {len(customers):,} customers")
    print(f"CSV records loaded: {len(orders):,} orders")

    pg_conn = None
    mysql_conn = None

    try:
        print("\nConnecting to PostgreSQL with verified TLS...")
        pg_conn = psycopg.connect(
            host="localhost",
            port=5432,
            dbname="testdb",
            user="tester",
            password="testpass",
            sslmode="verify-full",
            sslrootcert=str(CERT_FILE),
        )

        print("Connecting to MySQL with verified TLS...")
        mysql_conn = mysql.connector.connect(
            host="localhost",
            port=3307,
            database="testdb",
            user="tester",
            password="testpass",
            ssl_ca=str(CERT_FILE),
            ssl_verify_cert=True,
            ssl_verify_identity=True,
        )
        mysql_conn.autocommit = False

        with pg_conn.cursor() as cursor:
            cursor.execute(
                "SELECT (SELECT COUNT(*) FROM customers), "
                "(SELECT COUNT(*) FROM orders)"
            )
            pg_counts = cursor.fetchone()

        mysql_cursor = mysql_conn.cursor()
        mysql_cursor.execute(
            "SELECT (SELECT COUNT(*) FROM customers), "
            "(SELECT COUNT(*) FROM orders)"
        )
        mysql_counts = mysql_cursor.fetchone()
        mysql_cursor.close()

        if pg_counts != (0, 0):
            raise RuntimeError(
                f"PostgreSQL tables are not empty: {pg_counts}"
            )

        if mysql_counts != (0, 0):
            raise RuntimeError(
                f"MySQL tables are not empty: {mysql_counts}"
            )

        print("\nBoth databases are empty. Starting data loading.")

        with pg_conn.cursor() as cursor:
            insert_batches(
                cursor,
                "INSERT INTO customers "
                "(customer_id, full_name, email, city) "
                "VALUES (%s, %s, %s, %s)",
                customers,
                "PostgreSQL customers",
            )
            insert_batches(
                cursor,
                "INSERT INTO orders "
                "(order_id, customer_id, order_date, amount, status) "
                "VALUES (%s, %s, %s, %s, %s)",
                orders,
                "PostgreSQL orders",
            )

        mysql_cursor = mysql_conn.cursor()
        insert_batches(
            mysql_cursor,
            "INSERT INTO customers "
            "(customer_id, full_name, email, city) "
            "VALUES (%s, %s, %s, %s)",
            customers,
            "MySQL customers",
        )
        insert_batches(
            mysql_cursor,
            "INSERT INTO orders "
            "(order_id, customer_id, order_date, amount, status) "
            "VALUES (%s, %s, %s, %s, %s)",
            orders,
            "MySQL orders",
        )
        mysql_cursor.close()

        pg_conn.commit()
        mysql_conn.commit()

        print("\nData loading completed in both databases.")

    except Exception:
        if pg_conn is not None:
            pg_conn.rollback()
        if mysql_conn is not None:
            mysql_conn.rollback()
        print("\nLoading failed. Transactions were rolled back where possible.")
        raise

    finally:
        if pg_conn is not None:
            pg_conn.close()
        if mysql_conn is not None:
            mysql_conn.close()

if __name__ == "__main__":
    main()
