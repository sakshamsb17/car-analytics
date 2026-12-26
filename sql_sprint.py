import json
import sqlite3
import pandas as pd

with open("cars.json","r", encoding="utf-8") as f:
    raw=json.load(f)

conn=sqlite3.connect(":memory:")
cur=conn.cursor()

cur.execute("""
CREATE TABLE cars (
id INTEGER PRIMARY KEY AUTOINCREMENT,
brand TEXT,
model TEXT,
body_type TEXT,
fuel_type TEXT,
price_lakhs REAL,
service_kms INTEGER,
service_months INTEGER,
pros_count INTEGER,
cons_count INTEGER
)
""")

cur.execute("""
CREATE TABLE brand_segments(
brand TEXT PRIMARY KEY,
origin_region TEXT
)
""")

for key, c in raw.items():
    cur.execute(
        """
        INSERT INTO cars (
            brand, model, body_type, fuel_type, price_lakhs,
            service_kms, service_months, pros_count, cons_count
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            c.get("brand", "Unknown"),
            c.get("model", key.title()),
            str(c.get("body_type", "Unknown")).title(),
            str(c.get("fuel type", "Unknown")).title(),
            float(c.get("price_lakhs", 0)),
            int(c.get("service_kms", 10000)),
            int(c.get("service_months", 12)),
            len(c.get("pros", [])),
            len(c.get("cons", [])),
        ),
    )

brand_regions=[
    ("Volkswagen", "Germany"),
    ("Skoda","Czech Republic"),
    ("BMW","Germany"),
    ("Mercedes-Benz","Germany"),
    ("Audi","Gemrany"),
    ("Porsche","Germany"),
    ("Maruti Suzuki","India/ Japan"),
    ("Tata","India"),
    ("Mahindra","India"),
    ("Hyundai","South Korea"),
    ("Kia","South Korea"),
    ("Toyota","Japan"),
    ("Honda","Japan"),
]

cur.executemany(
    "INSERT OR IGNORE INTO brand_segments (brand,origin_region) values (?,?)",
    brand_regions,
)

conn.commit()

def run_query(title,sql):
    print(f"\n=== {title} ===")
    print(pd.read_sql_query(sql,conn).to_string(index=False))

run_query(
    "1 Brands with >=2 models priced above 15L",
    """ 
    SELECT brand, COUNT(*) AS model_count
    FROM cars
    WHERE price_lakhs > 15
    GROUP BY brand
    HAVING COUNT(*) >=2
    ORDER BY model_count DESC;
    """,
)

run_query("2. CArs priced above the overall average",
"""SELECT brand,model,price_lakhs
FROM cars
WHERE price_lakhs > (SELECT AVG(price_lakhs) FROM cars)
ORDER BY price_lakhs DESC;  
"""
)

run_query(
    "3. Cars with brand origin (LEFT JOIN)",
    """
    SELECT c.brand,c.model,c.price_lakhs, b.origin_region
    FROM cars AS c
    LEFT JOIN brand_segments AS b
    ON c.brand=b.brand
    ORDER BY c.brand,c.price_lakhs
    """,
)

run_query("4. Each car alongside its brand's average price",
"""
SELECT brand,
model,
price_lakhs,
ROUND(AVG(price_lakhs) OVER (PARTITION by brand),1) AS brand_avg
FROM cars
ORDER BY brand,price_lakhs DESC;
""",
)
conn.close()
