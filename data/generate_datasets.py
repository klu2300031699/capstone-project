"""
Dataset Generator — creates evaluation datasets with both naturally occurring
and synthetically introduced data quality problems.

Generates three datasets:
  1. Sales dataset (~120K records)
  2. Survey dataset (~50K records)
  3. Sensor/IoT dataset (~150K records)

Each contains: missing values, duplicates, near-duplicates, format inconsistencies,
type incompatibilities, and numerical outliers.
"""

import pandas as pd
import numpy as np
import os
import random
import string
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)))


def generate_sales_dataset(n_rows: int = 120000) -> pd.DataFrame:
    """
    Generate a sales transaction dataset with quality problems.

    Columns: order_id, customer_id, customer_name, email, phone,
             product_name, category, price, quantity, total_amount,
             order_date, ship_date, region, payment_method, discount, rating
    """
    print(f"Generating sales dataset ({n_rows:,} rows)...")

    # Base data
    categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Food", "Toys"]
    regions = ["North", "South", "East", "West", "Central"]
    payment_methods = ["Credit Card", "Debit Card", "PayPal", "Cash", "Bank Transfer"]
    first_names = ["John", "Jane", "Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Henry",
                   "Isla", "Jack", "Kate", "Liam", "Mia", "Noah", "Olivia", "Paul", "Quinn", "Rose"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
    products = {
        "Electronics": ["Laptop", "Smartphone", "Tablet", "Headphones", "Camera", "Smartwatch", "Speaker"],
        "Clothing": ["T-Shirt", "Jeans", "Jacket", "Dress", "Shoes", "Hat", "Scarf"],
        "Home & Garden": ["Lamp", "Rug", "Plant Pot", "Curtains", "Cushion", "Candle", "Vase"],
        "Sports": ["Basketball", "Tennis Racket", "Yoga Mat", "Dumbbells", "Running Shoes", "Bicycle"],
        "Books": ["Novel", "Textbook", "Cookbook", "Biography", "Comic", "Journal"],
        "Food": ["Chocolate", "Coffee", "Tea", "Snack Pack", "Organic Honey", "Olive Oil"],
        "Toys": ["Lego Set", "Board Game", "Puzzle", "Action Figure", "Doll", "RC Car"],
    }

    data = []
    base_date = datetime(2023, 1, 1)

    for i in range(n_rows):
        cat = random.choice(categories)
        product = random.choice(products[cat])
        first = random.choice(first_names)
        last = random.choice(last_names)
        price = round(random.uniform(5, 500), 2)
        qty = random.randint(1, 10)

        order_date = base_date + timedelta(days=random.randint(0, 730))
        ship_date = order_date + timedelta(days=random.randint(1, 14))

        data.append({
            "order_id": f"ORD-{i+1:06d}",
            "customer_id": f"CUST-{random.randint(1, 20000):05d}",
            "customer_name": f"{first} {last}",
            "email": f"{first.lower()}.{last.lower()}{random.randint(1,99)}@{'gmail.com' if random.random() > 0.3 else 'yahoo.com'}",
            "phone": f"({random.randint(200,999)}) {random.randint(100,999)}-{random.randint(1000,9999)}",
            "product_name": product,
            "category": cat,
            "price": price,
            "quantity": qty,
            "total_amount": round(price * qty, 2),
            "order_date": order_date.strftime("%Y-%m-%d"),
            "ship_date": ship_date.strftime("%Y-%m-%d"),
            "region": random.choice(regions),
            "payment_method": random.choice(payment_methods),
            "discount": round(random.uniform(0, 0.3), 2) if random.random() > 0.6 else 0.0,
            "rating": random.randint(1, 5),
        })

    df = pd.DataFrame(data)

    # ─── Introduce Quality Problems ───

    # 1. Missing values (5-15% in some columns)
    for col, pct in [("email", 0.08), ("phone", 0.12), ("rating", 0.10),
                      ("discount", 0.06), ("ship_date", 0.05), ("category", 0.03)]:
        mask = np.random.random(n_rows) < pct
        df.loc[mask, col] = np.nan

    # 2. Exact duplicates (~2%)
    n_dup = int(n_rows * 0.02)
    dup_indices = np.random.choice(n_rows, n_dup, replace=False)
    dup_rows = df.iloc[dup_indices].copy()
    df = pd.concat([df, dup_rows], ignore_index=True)

    # 3. Near-duplicates (slightly modified records)
    n_near_dup = 500
    near_dup_indices = np.random.choice(n_rows, n_near_dup, replace=False)
    for idx in near_dup_indices:
        row = df.iloc[idx].copy()
        # Slightly modify name
        name = row["customer_name"]
        if len(name) > 3:
            pos = random.randint(1, len(name) - 2)
            name = name[:pos] + random.choice("aeiouy") + name[pos+1:]
        row["customer_name"] = name
        row["order_id"] = f"ORD-{n_rows + n_dup + len(df) - n_rows:06d}"
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

    # 4. Format inconsistencies
    # Mix date formats
    format_indices = np.random.choice(len(df), int(len(df) * 0.05), replace=False)
    for idx in format_indices:
        if pd.notna(df.at[idx, "order_date"]):
            try:
                d = datetime.strptime(str(df.at[idx, "order_date"]), "%Y-%m-%d")
                df.at[idx, "order_date"] = d.strftime("%m/%d/%Y")
            except:
                pass

    # Mix phone formats
    phone_indices = np.random.choice(len(df), int(len(df) * 0.08), replace=False)
    for idx in phone_indices:
        if pd.notna(df.at[idx, "phone"]):
            digits = ''.join(filter(str.isdigit, str(df.at[idx, "phone"])))
            if len(digits) >= 10:
                df.at[idx, "phone"] = f"{digits[:3]}.{digits[3:6]}.{digits[6:10]}"

    # 5. Type incompatibilities (numeric as string, etc.)
    # Must convert columns to object dtype first (pandas 3.x is strict)
    df["price"] = df["price"].astype(object)
    type_indices = np.random.choice(len(df), int(len(df) * 0.03), replace=False)
    for idx in type_indices:
        df.at[idx, "price"] = f"${df.at[idx, 'price']}"

    df["quantity"] = df["quantity"].astype(object)
    type_indices2 = np.random.choice(len(df), int(len(df) * 0.02), replace=False)
    for idx in type_indices2:
        df.at[idx, "quantity"] = random.choice(["five", "three", "N/A", "unknown", ""])

    # 6. Outliers
    outlier_indices = np.random.choice(len(df), int(len(df) * 0.01), replace=False)
    for idx in outlier_indices:
        df.at[idx, "total_amount"] = round(random.uniform(50000, 500000), 2)

    outlier_indices2 = np.random.choice(len(df), int(len(df) * 0.005), replace=False)
    for idx in outlier_indices2:
        df.at[idx, "price"] = round(random.uniform(-100, -1), 2)

    print(f"  [OK] Generated {len(df):,} rows with quality problems")
    return df


def generate_survey_dataset(n_rows: int = 50000) -> pd.DataFrame:
    """
    Generate a survey response dataset with quality problems.

    Columns: response_id, respondent_name, age, gender, email, city, state,
             satisfaction_score, likelihood_to_recommend, feedback_text,
             survey_date, completion_time_min, channel
    """
    print(f"Generating survey dataset ({n_rows:,} rows)...")

    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
              "Philadelphia", "San Antonio", "San Diego", "Dallas", "Austin"]
    states = ["NY", "CA", "IL", "TX", "AZ", "PA", "TX", "CA", "TX", "TX"]
    channels = ["Online", "Phone", "In-Person", "Email", "Mobile App"]
    genders = ["Male", "Female", "Non-binary", "Prefer not to say"]
    first_names = ["Emma", "Liam", "Sophia", "Noah", "Ava", "William", "Isabella", "James", "Mia", "Oliver",
                   "Charlotte", "Benjamin", "Amelia", "Lucas", "Harper", "Mason", "Evelyn", "Logan", "Abigail", "Alexander"]
    last_names = ["Anderson", "Thomas", "Jackson", "White", "Harris", "Martin", "Thompson", "Clark", "Lewis", "Walker"]

    feedbacks = [
        "Great service, very satisfied!",
        "Could be better, waiting times are too long.",
        "Excellent product quality.",
        "Not happy with the customer support.",
        "Would definitely recommend to friends.",
        "Average experience, nothing special.",
        "The website is difficult to navigate.",
        "Fast delivery and good packaging.",
        "Price is too high for the quality offered.",
        "Love the new features in the latest update.",
    ]

    data = []
    base_date = datetime(2024, 1, 1)

    for i in range(n_rows):
        city_idx = random.randint(0, len(cities) - 1)
        first = random.choice(first_names)
        last = random.choice(last_names)

        data.append({
            "response_id": f"RESP-{i+1:06d}",
            "respondent_name": f"{first} {last}",
            "age": random.randint(18, 85),
            "gender": random.choice(genders),
            "email": f"{first.lower()}{last.lower()}{random.randint(1,999)}@example.com",
            "city": cities[city_idx],
            "state": states[city_idx],
            "satisfaction_score": random.randint(1, 10),
            "likelihood_to_recommend": random.randint(0, 10),
            "feedback_text": random.choice(feedbacks),
            "survey_date": (base_date + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d"),
            "completion_time_min": round(random.uniform(2, 45), 1),
            "channel": random.choice(channels),
        })

    df = pd.DataFrame(data)

    # ─── Introduce Quality Problems ───

    # 1. Missing values
    for col, pct in [("age", 0.07), ("email", 0.15), ("feedback_text", 0.10),
                      ("satisfaction_score", 0.05), ("gender", 0.08)]:
        mask = np.random.random(n_rows) < pct
        df.loc[mask, col] = np.nan

    # 2. Exact duplicates
    n_dup = int(n_rows * 0.015)
    dup_rows = df.iloc[np.random.choice(n_rows, n_dup, replace=False)].copy()
    df = pd.concat([df, dup_rows], ignore_index=True)

    # 3. Near-duplicates
    n_near = 300
    for idx in np.random.choice(n_rows, n_near, replace=False):
        row = df.iloc[idx].copy()
        row["response_id"] = f"RESP-{n_rows + len(df):06d}"
        name = row["respondent_name"]
        if len(name) > 4:
            row["respondent_name"] = name.replace(name[2], random.choice("aeiouxyz"), 1)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

    # 4. Inconsistent gender values
    gender_indices = np.random.choice(len(df), int(len(df) * 0.04), replace=False)
    gender_variants = ["male", "M", "MALE", "female", "F", "FEMALE", "m", "f"]
    for idx in gender_indices:
        if pd.notna(df.at[idx, "gender"]):
            df.at[idx, "gender"] = random.choice(gender_variants)

    # 5. Rating scale inconsistencies (some 1-5, some 1-100)
    scale_indices = np.random.choice(len(df), int(len(df) * 0.03), replace=False)
    for idx in scale_indices:
        if pd.notna(df.at[idx, "satisfaction_score"]):
            df.at[idx, "satisfaction_score"] = random.randint(50, 100)

    # 6. Outliers
    outlier_indices = np.random.choice(len(df), int(len(df) * 0.01), replace=False)
    for idx in outlier_indices:
        df.at[idx, "age"] = random.choice([0, 1, 2, 150, 200, -5])
        df.at[idx, "completion_time_min"] = round(random.uniform(500, 2000), 1)

    print(f"  [OK] Generated {len(df):,} rows with quality problems")
    return df


def generate_sensor_dataset(n_rows: int = 150000) -> pd.DataFrame:
    """
    Generate a sensor/IoT dataset with quality problems.

    Columns: reading_id, sensor_id, sensor_type, timestamp, temperature,
             humidity, pressure, voltage, status, location, latitude, longitude
    """
    print(f"Generating sensor dataset ({n_rows:,} rows)...")

    sensor_types = ["Temperature", "Humidity", "Pressure", "Multi-Sensor"]
    locations = ["Building A", "Building B", "Warehouse 1", "Warehouse 2",
                 "Outdoor-North", "Outdoor-South", "Lab 1", "Lab 2"]
    statuses = ["Active", "Warning", "Error", "Maintenance", "Offline"]

    data = []
    base_time = datetime(2024, 6, 1)

    for i in range(n_rows):
        sensor_id = f"SENSOR-{random.randint(1, 500):04d}"
        sensor_type = random.choice(sensor_types)
        ts = base_time + timedelta(seconds=i * 30 + random.randint(-10, 10))
        loc = random.choice(locations)

        # Base lat/lon for location
        base_lat = 40.7128 + random.uniform(-0.1, 0.1)
        base_lon = -74.0060 + random.uniform(-0.1, 0.1)

        data.append({
            "reading_id": i + 1,
            "sensor_id": sensor_id,
            "sensor_type": sensor_type,
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "temperature": round(random.gauss(22, 5), 2),
            "humidity": round(random.gauss(55, 15), 2),
            "pressure": round(random.gauss(1013.25, 10), 2),
            "voltage": round(random.gauss(3.3, 0.2), 3),
            "status": random.choices(statuses, weights=[70, 15, 5, 5, 5])[0],
            "location": loc,
            "latitude": round(base_lat, 6),
            "longitude": round(base_lon, 6),
        })

    df = pd.DataFrame(data)

    # ─── Introduce Quality Problems ───

    # 1. Missing values
    for col, pct in [("temperature", 0.04), ("humidity", 0.06), ("pressure", 0.03),
                      ("voltage", 0.05), ("timestamp", 0.02), ("location", 0.03)]:
        mask = np.random.random(n_rows) < pct
        df.loc[mask, col] = np.nan

    # 2. Exact duplicates (sensor re-transmissions)
    n_dup = int(n_rows * 0.025)
    dup_rows = df.iloc[np.random.choice(n_rows, n_dup, replace=False)].copy()
    df = pd.concat([df, dup_rows], ignore_index=True)

    # 3. Timestamp format inconsistencies
    ts_indices = np.random.choice(len(df), int(len(df) * 0.06), replace=False)
    for idx in ts_indices:
        if pd.notna(df.at[idx, "timestamp"]):
            try:
                ts = datetime.strptime(str(df.at[idx, "timestamp"]), "%Y-%m-%d %H:%M:%S")
                fmt = random.choice(["%d/%m/%Y %H:%M", "%m-%d-%Y %I:%M %p", "%Y%m%d_%H%M%S"])
                df.at[idx, "timestamp"] = ts.strftime(fmt)
            except:
                pass

    # 4. Sensor reading outliers
    temp_outlier_idx = np.random.choice(len(df), int(len(df) * 0.008), replace=False)
    for idx in temp_outlier_idx:
        df.at[idx, "temperature"] = round(random.uniform(-50, 80), 2)

    voltage_outlier_idx = np.random.choice(len(df), int(len(df) * 0.005), replace=False)
    for idx in voltage_outlier_idx:
        df.at[idx, "voltage"] = round(random.uniform(0, 0.1), 3)

    pressure_outlier_idx = np.random.choice(len(df), int(len(df) * 0.006), replace=False)
    for idx in pressure_outlier_idx:
        df.at[idx, "pressure"] = round(random.uniform(900, 1100), 2)

    # 5. Type incompatibilities
    # Must convert column to object dtype first (pandas 3.x is strict)
    df["temperature"] = df["temperature"].astype(object)
    type_idx = np.random.choice(len(df), int(len(df) * 0.02), replace=False)
    for idx in type_idx:
        df.at[idx, "temperature"] = random.choice(["ERR", "N/A", "fault", "--", ""])

    # 6. Status inconsistencies
    status_idx = np.random.choice(len(df), int(len(df) * 0.04), replace=False)
    status_variants = ["active", "ACTIVE", "Act.", "warning", "WARN", "err", "ERROR", "offline", "OFF"]
    for idx in status_idx:
        df.at[idx, "status"] = random.choice(status_variants)

    print(f"  [OK] Generated {len(df):,} rows with quality problems")
    return df


def main():
    """Generate all evaluation datasets."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 60)
    print("Generating Evaluation Datasets")
    print("=" * 60)

    # 1. Sales Dataset
    sales_df = generate_sales_dataset()
    sales_path = os.path.join(OUTPUT_DIR, "sales_dataset.csv")
    sales_df.to_csv(sales_path, index=False)
    print(f"  Saved to: {sales_path}")
    print(f"  Size: {os.path.getsize(sales_path) / (1024*1024):.1f} MB")
    print()

    # 2. Survey Dataset
    survey_df = generate_survey_dataset()
    survey_path = os.path.join(OUTPUT_DIR, "survey_dataset.csv")
    survey_df.to_csv(survey_path, index=False)
    print(f"  Saved to: {survey_path}")
    print(f"  Size: {os.path.getsize(survey_path) / (1024*1024):.1f} MB")
    print()

    # 3. Sensor Dataset
    sensor_df = generate_sensor_dataset()
    sensor_path = os.path.join(OUTPUT_DIR, "sensor_dataset.csv")
    sensor_df.to_csv(sensor_path, index=False)
    print(f"  Saved to: {sensor_path}")
    print(f"  Size: {os.path.getsize(sensor_path) / (1024*1024):.1f} MB")
    print()

    print("=" * 60)
    print("All datasets generated successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
