import csv
import random
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent
CUSTOMER_COUNT = 10_000
ORDER_COUNT = 50_000
RANDOM_SEED = 42

random.seed(RANDOM_SEED)

cities = [
    "Tirana", "Durres", "Vlore", "Shkoder", "Elbasan",
    "Korce", "Fier", "Berat", "Pristina", "Skopje"
]

statuses = ["pending", "paid", "shipped", "cancelled"]

first_names = [
    "Arben", "Elira", "Dritan", "Mira", "Luan",
    "Anila", "Besnik", "Sara", "Ilir", "Era"
]

last_names = [
    "Hoxha", "Krasniqi", "Berisha", "Dervishi", "Gashi",
    "Kola", "Shehu", "Meta", "Leka", "Basha"
]

with (OUTPUT_DIR / "customers.csv").open(
    "w", newline="", encoding="utf-8"
) as file:
    writer = csv.writer(file)
    writer.writerow(["customer_id", "full_name", "email", "city"])

    for customer_id in range(1, CUSTOMER_COUNT + 1):
        full_name = (
            f"{random.choice(first_names)} "
            f"{random.choice(last_names)}"
        )
        email = f"customer{customer_id}@example.test"
        city = random.choice(cities)

        writer.writerow([customer_id, full_name, email, city])

start_date = datetime(2024, 1, 1)

with (OUTPUT_DIR / "orders.csv").open(
    "w", newline="", encoding="utf-8"
) as file:
    writer = csv.writer(file)
    writer.writerow([
        "order_id", "customer_id", "order_date", "amount", "status"
    ])

    for order_id in range(1, ORDER_COUNT + 1):
        customer_id = random.randint(1, CUSTOMER_COUNT)
        order_date = start_date + timedelta(
            days=random.randint(0, 730),
            seconds=random.randint(0, 86399)
        )
        amount = Decimal(
            str(round(random.uniform(5, 1000), 2))
        )
        status = random.choice(statuses)

        writer.writerow([
            order_id,
            customer_id,
            order_date.strftime("%Y-%m-%d %H:%M:%S"),
            f"{amount:.2f}",
            status
        ])

print("Dataset generation completed.")
print(f"Customers: {CUSTOMER_COUNT}")
print(f"Orders: {ORDER_COUNT}")
print(f"Random seed: {RANDOM_SEED}")
print(f"Output directory: {OUTPUT_DIR}")
