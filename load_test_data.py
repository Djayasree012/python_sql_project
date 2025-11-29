import mysql.connector
from datetime import datetime, timedelta

# ---------- Database Connection ----------
conn = mysql.connector.connect(
    host="localhost",
    user="root",          # change this
    password="Djayasree1507",  # change this
    database="energy_db"
)
cursor = conn.cursor()

# ---------- Create Tables if not exist ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS household_usage (
    id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE UNIQUE,
    units_consumed FLOAT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS solar_generation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE UNIQUE,
    units_generated FLOAT
)
""")

# ---------- Insert Sample Data (last 7 days) ----------
today = datetime.today().date()
sample_data = [
    (today - timedelta(days=6), 12, 6),
    (today - timedelta(days=5), 14, 7),
    (today - timedelta(days=4), 18, 9),
    (today - timedelta(days=3), 20, 10),
    (today - timedelta(days=2), 22, 8),
    (today - timedelta(days=1), 16, 5),
    (today, 19, 7),
]

for date, usage, solar in sample_data:
    # Household Usage
    cursor.execute("SELECT id FROM household_usage WHERE date=%s", (date,))
    if cursor.fetchone():
        cursor.execute("UPDATE household_usage SET units_consumed=%s WHERE date=%s", (usage, date))
    else:
        cursor.execute("INSERT INTO household_usage (date, units_consumed) VALUES (%s, %s)", (date, usage))

    # Solar Generation
    cursor.execute("SELECT id FROM solar_generation WHERE date=%s", (date,))
    if cursor.fetchone():
        cursor.execute("UPDATE solar_generation SET units_generated=%s WHERE date=%s", (solar, date))
    else:
        cursor.execute("INSERT INTO solar_generation (date, units_generated) VALUES (%s, %s)", (date, solar))

conn.commit()
print("✅ Test data inserted successfully!")

cursor.close()
conn.close()
