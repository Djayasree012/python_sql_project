import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# ---------- Database Connection ----------
conn = mysql.connector.connect(
    host="localhost",
    user="root",           # change this
    password="Djayasree1507",  # change this
    database="energy_db"
)
cursor = conn.cursor()

# ---------- Fetch Data ----------
query = """
SELECT h.date, h.units_consumed, s.units_generated
FROM household_usage h
JOIN solar_generation s ON h.date = s.date
ORDER BY h.date
"""
cursor.execute(query)
rows = cursor.fetchall()

if not rows:
    print("⚠️ No data available in database.")
    cursor.close()
    conn.close()
    exit()

# ---------- Create DataFrame ----------
df = pd.DataFrame(rows, columns=["Date", "Usage", "Solar"])
df["Net Units"] = (df["Usage"] - df["Solar"]).clip(lower=0)

# ---------- Display Data ----------
print("\n📊 All Stored Energy Data:\n")
print(df)

# ---------- Plot Graph ----------
plt.figure(figsize=(8,5))
plt.plot(df["Date"], df["Usage"], marker="o", color="blue", label="Household Usage (kWh)")
plt.plot(df["Date"], df["Solar"], marker="o", color="orange", label="Solar Generation (kWh)")
plt.plot(df["Date"], df["Net Units"], marker="o", linestyle="--", color="green", label="Net Consumption (kWh)")

plt.title("Energy Usage History")
plt.xlabel("Date")
plt.ylabel("Units (kWh)")
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()

# Save & show
plt.savefig("energy_history.png")
print("\n📁 Graph saved as 'energy_history.png'")
plt.show()

# ---------- Close Connection ----------
cursor.close()
conn.close()
