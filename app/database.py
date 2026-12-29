import sqlite3

DB_NAME = "orders.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer TEXT,
            product TEXT,
            status TEXT
        )
    """)
    sample_orders = [
        (101, "Ravi", "Shoes", "Shipped"),
        (102, "Priya", "Headphones", "Delivered"),
        (103, "Arjun", "Backpack", "Processing"),
    ]
    conn.executemany("INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?)", sample_orders)
    conn.commit()
    conn.close()


def get_order(order_id):
    conn = sqlite3.connect(DB_NAME)
    row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    conn.close()
    return row


def cancel_order(order_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.execute(
        "UPDATE orders SET status = 'Cancelled' WHERE order_id = ? AND status = 'Processing'",
        (order_id,),
    )
    conn.commit()
    conn.close()
    return cursor.rowcount == 1


if __name__ == "__main__":
    create_database()
    print(get_order(101))