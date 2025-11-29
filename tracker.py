import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# ---------- Database Connection ----------
conn = mysql.connector.connect(
    host="localhost",
    user="root",          # change this
    password="Djayasree1507",  # change this
    database="energy_db"
)
cursor = conn.cursor()

# ---------- Step 1: Create Tables if not exist ----------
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

# ---------- Step 2: Take Daily Input ----------
date_str = input("Enter date (YYYY-MM-DD): ")
try:
    date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
except ValueError:
    print("❌ Invalid date format! Use YYYY-MM-DD")
    exit()

usage = float(input("Enter household electricity usage (kWh): "))
solar = float(input("Enter solar energy generated (kWh): "))

# ---------- Step 3: Insert or Update SQL ----------
# Household Usage
cursor.execute("SELECT id FROM household_usage WHERE date=%s", (date_obj,))
if cursor.fetchone():
    cursor.execute("UPDATE household_usage SET units_consumed=%s WHERE date=%s", (usage, date_obj))
else:
    cursor.execute("INSERT INTO household_usage (date, units_consumed) VALUES (%s, %s)", (date_obj, usage))

# Solar Generation
cursor.execute("SELECT id FROM solar_generation WHERE date=%s", (date_obj,))
if cursor.fetchone():
    cursor.execute("UPDATE solar_generation SET units_generated=%s WHERE date=%s", (solar, date_obj))
else:
    cursor.execute("INSERT INTO solar_generation (date, units_generated) VALUES (%s, %s)", (date_obj, solar))

conn.commit()
print("✅ Data saved to database!")

# ---------- Step 4: Fetch Data ----------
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
    exit()

df = pd.DataFrame(rows, columns=["Date", "Usage", "Solar"])
df["Net Units"] = (df["Usage"] - df["Solar"]).clip(lower=0)

# ---------- Step 5: Calculations ----------
rate_per_unit = 6.5  # ₹ per unit
predicted_bill = df["Net Units"].sum() * rate_per_unit
solar_contribution = (df["Solar"].sum() / df["Usage"].sum()) * 100

# ---------- Step 6: Output ----------
print("\n📊 Daily Data:")
print(df)

print(f"\n💡 Predicted Monthly Bill: ₹{predicted_bill:.2f}")
print(f"🌞 Solar Contribution: {solar_contribution:.2f}%")

# ---------- Step 7: Power-Saving Tips ----------
print("\n--- Power Saving Tips ---")
if df["Usage"].mean() > 15:
    print("- ⚡ Try reducing appliance usage during peak hours.")
if solar_contribution < 40:
    print("- 🌞 Increase solar panel efficiency (clean panels, adjust angle).")
print("- 💡 Switch to LED bulbs & turn off unused devices.")

# ---------- Step 8: Alerts ----------
print("\n--- Alerts ---")
if df["Usage"].iloc[-1] > 20:
    print("🚨 High electricity usage detected today!")
if df["Solar"].iloc[-1] < 5:
    print("⚠️ Low solar generation today.")
if predicted_bill > 2000:
    print("🚨 High monthly bill predicted! Take action.")
else:
    print("✅ No critical alerts. Usage under control.")

# ---------- Step 9: Graph ----------
plt.figure(figsize=(8,5))
plt.plot(df["Date"], df["Usage"], label="Household Usage (kWh)", marker="o", color="blue")
plt.plot(df["Date"], df["Solar"], label="Solar Generation (kWh)", marker="o", color="orange")
plt.plot(df["Date"], df["Net Units"], label="Net Consumption (kWh)", linestyle="--", color="green")

plt.xlabel("Date")
plt.ylabel("Units (kWh)")
plt.title("Energy Usage vs Solar Generation")
plt.legend()
plt.grid(True)

# Save graph as PNG + show
plt.savefig("energy_report.png")
print("\n📁 Graph saved as 'energy_report.png'")
plt.show()

# ---------- Close Connection ----------
cursor.close()
conn.close()
