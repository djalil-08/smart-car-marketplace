"""generate_dataset.py — Big Data section
Creates a realistic dataset (CSV files) for the Smart Car Marketplace.
Usage:  python generate_dataset.py
Outputs CSVs into ./dataset/  (IDs start high so they never clash with seed data)
"""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)          # reproducible
N_CUSTOMERS = 500
N_SUPPLIERS = 8
N_VEHICLES  = 1200
N_EMPLOYEES = 6
OUT = "dataset"
os.makedirs(OUT, exist_ok=True)

DZ_CITIES = ["Algiers", "Oran", "Constantine", "Annaba", "Blida",
             "Setif", "Tlemcen", "Bejaia", "Tizi Ouzou", "Batna"]
BRANDS = ["Renault", "Peugeot", "Toyota", "Hyundai", "Volkswagen",
          "Fiat", "Chery", "Kia", "Dacia", "Nissan"]
MODELS = {b: [f"{b[:3].upper()}{i}" for i in range(1, 5)] for b in BRANDS}
COLORS = ["White", "Black", "Silver", "Grey", "Blue", "Red", "Beige"]
FIRST = ["Amine","Lina","Yacine","Sara","Karim","Nadia","Walid","Imane",
         "Sofiane","Meriem","Adel","Hiba","Rachid","Dounia"]
LAST  = ["Benali","Haddad","Merah","Boudiaf","Zerrouki","Belkacem",
         "Hamidi","Saadi","Mansouri","Guedjali"]

def full_name():
    return rng.choice(FIRST), rng.choice(LAST)

# ---------------- customers ----------------
cf, cl = zip(*[full_name() for _ in range(N_CUSTOMERS)])
customers = pd.DataFrame({
    "customer_id": range(1000, 1000 + N_CUSTOMERS),
    "first_name": cf,
    "last_name": cl,
    "phone": [f"05{rng.integers(10000000, 99999999)}" for _ in range(N_CUSTOMERS)],
    "email": [f"{f.lower()}.{l.lower()}{i}@mail.dz"
              for i, (f, l) in enumerate(zip(cf, cl))],
    "address": [f"{rng.choice(DZ_CITIES)}" for _ in range(N_CUSTOMERS)],
})

# ---------------- suppliers ----------------
suppliers = pd.DataFrame({
    "supplier_id": range(10, 10 + N_SUPPLIERS),
    "name": [f"Auto Supplier {chr(65+i)}" for i in range(N_SUPPLIERS)],
    "phone": [f"06{rng.integers(10000000, 99999999)}" for _ in range(N_SUPPLIERS)],
    "address": rng.choice(DZ_CITIES, N_SUPPLIERS),
})

# ---------------- vehicles ----------------
brand = rng.choice(BRANDS, N_VEHICLES)
years = rng.integers(2005, 2026, N_VEHICLES)
cond  = np.where(years >= 2023, "new", "used")
mileage = np.where(cond == "new", 0,
                   rng.integers(5_000, 180_000, N_VEHICLES))
base = {"Renault": 1.8e6, "Peugeot": 2.6e6, "Toyota": 2.2e6, "Hyundai": 2.9e6,
        "Volkswagen": 3.2e6, "Fiat": 1.6e6, "Chery": 2.1e6, "Kia": 2.7e6,
        "Dacia": 1.5e6, "Nissan": 2.4e6}
price = np.array([rng.normal(base[b], 0.15 * base[b]) for b in brand])
depreciation = np.power(0.92, 2026 - years)     # older = cheaper
price = np.maximum(price * depreciation, 250_000).round(2)

vehicles = pd.DataFrame({
    "vehicle_id": range(10000, 10000 + N_VEHICLES),
    "brand": brand,
    "model": [rng.choice(MODELS[b]) for b in brand],
    "year": years,
    "price": price,
    "color": rng.choice(COLORS, N_VEHICLES),
    "mileage": mileage,
    "condition": cond,
    "status": "available",
    "supplier_id": rng.choice(suppliers.supplier_id, N_VEHICLES),
})

# ---------------- employees ----------------
ef, el = zip(*[full_name() for _ in range(N_EMPLOYEES)])
employees = pd.DataFrame({
    "employee_id": range(100, 100 + N_EMPLOYEES),
    "name": [f"{f} {l}" for f, l in zip(ef, el)],
    "position": ["sales"] * (N_EMPLOYEES - 1) + ["admin"],
    "phone": [f"07{rng.integers(10000000, 99999999)}" for _ in range(N_EMPLOYEES)],
    "email": [f"emp{i}@scms.dz" for i in range(N_EMPLOYEES)],
    "password_hash": ["hash_placeholder"] * N_EMPLOYEES,  # replace in real app
})

# ---------------- sales & payments (last 24 months) ----------------
n_sales = 700
sold_idx = rng.choice(N_VEHICLES, n_sales, replace=False)
sale_days = rng.integers(0, 730, n_sales)
sale_dates = pd.to_datetime("2024-12-11") + pd.to_timedelta(sale_days, unit="D")
sold_vehicles = vehicles.iloc[sold_idx]
markup = rng.uniform(1.08, 1.25, n_sales)

sales = pd.DataFrame({
    "sale_id": range(1000, 1000 + n_sales),
    "sale_date": sale_dates,
    "amount": (sold_vehicles.price.values * markup).round(2),
    "customer_id": rng.choice(customers.customer_id, n_sales),
    "vehicle_id": sold_vehicles.vehicle_id.values,
    "employee_id": rng.choice(employees.employee_id, n_sales),
}).sort_values("sale_date").reset_index(drop=True)
sales["sale_id"] = range(1000, 1000 + n_sales)

# mark vehicles sold (to keep inventory view realistic)
vehicles.loc[vehicles.vehicle_id.isin(sales.vehicle_id), "status"] = "sold"

payments = pd.DataFrame({
    "payment_id": range(1000, 1000 + n_sales),
    "sale_id": sales.sale_id,
    "method": rng.choice(["cash", "card", "bank_transfer", "financing"], n_sales,
                         p=[0.25, 0.35, 0.25, 0.15]),
    "amount": sales.amount,
    "paid_at": sales.sale_date,
})

for name, df in [("customers", customers), ("suppliers", suppliers),
                 ("vehicles", vehicles), ("employees", employees),
                 ("sales", sales), ("payments", payments)]:
    df.to_csv(f"{OUT}/{name}.csv", index=False)
    print(f"{name}.csv : {len(df)} rows")
print("Done. Load them with load_to_db.py")
