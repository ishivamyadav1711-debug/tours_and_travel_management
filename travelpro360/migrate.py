import sqlite3


def migrate():
    conn = sqlite3.connect("yatraverse.db")
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE bookings ADD COLUMN tour_id VARCHAR(20) REFERENCES tours(id) ON DELETE SET NULL;")
        print("Successfully added tour_id to bookings table.")
    except sqlite3.OperationalError as e:
        print(f"Migration error: {e}")
    conn.commit()
    conn.close()


if __name__ == "__main__":
    migrate()
