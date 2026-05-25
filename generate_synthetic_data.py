import os
import pandas as pd
import numpy as np
from dotenv import load_dotenv

# Load environment variables (if any) – currently not needed for data generation
load_dotenv()

# Base directory for data files
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

def generate_machines(num_machines: int = 4):
    machines = []
    for i in range(1, num_machines + 1):
        machines.append({
            "machine_id": f"M{i}",
            "name": f"Machine {i}",
            "daily_capacity": int(np.random.uniform(80, 150)),  # random capacity
            "bottleneck_risk": np.random.choice(["Low", "Medium", "High"])
        })
    return machines

def generate_suppliers(num_suppliers: int = 3):
    suppliers = []
    for i in range(1, num_suppliers + 1):
        suppliers.append({
            "supplier_id": f"S{i}",
            "name": f"Supplier {i}",
            "lead_time_days": int(np.random.uniform(2, 7)),
            "reliability_score": round(np.random.uniform(0.85, 0.99), 2)
        })
    return suppliers

def generate_inventory(suppliers):
    """Generate the three inventory items expected by simulation.py:
    Raw_Metal (supplied by S1), Circuit_Boards (supplied by S2 if available),
    and Finished_Goods (produced output, no supplier).
    """
    # Determine supplier IDs available
    supplier_ids = [s["supplier_id"] for s in suppliers]

    # Raw_Metal – always tied to supplier S1
    raw_metal_supplier = supplier_ids[0] if supplier_ids else None
    inventory = [
        {
            "item_id": "Raw_Metal",
            "current_stock": int(np.random.uniform(300, 800)),
            "reorder_point": int(np.random.uniform(150, 300)),
            "supplier_id": raw_metal_supplier,
        },
        {
            "item_id": "Circuit_Boards",
            "current_stock": int(np.random.uniform(300, 800)),
            "reorder_point": int(np.random.uniform(150, 300)),
            "supplier_id": supplier_ids[1] if len(supplier_ids) > 1 else raw_metal_supplier,
        },
        {
            "item_id": "Finished_Goods",
            "current_stock": int(np.random.uniform(20, 100)),
            "reorder_point": 50,
            "supplier_id": None,
        },
    ]
    return inventory

def generate_baseline_demand(days: int = 30, base_demand: int = 80):
    np.random.seed(42)  # reproducible baseline pattern
    demand_values = [int(base_demand + np.random.normal(0, 10)) for _ in range(days)]
    return pd.DataFrame({"day": list(range(1, days + 1)), "demand": demand_values})

def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    # Dynamic generation parameters – you can tweak these numbers later
    num_machines = np.random.randint(3, 7)  # 3‑6 machines
    num_suppliers = np.random.randint(2, 5)  # 2‑4 suppliers

    machines = generate_machines(num_machines)
    pd.DataFrame(machines).to_csv(os.path.join(DATA_DIR, "machines.csv"), index=False)

    suppliers = generate_suppliers(num_suppliers)
    pd.DataFrame(suppliers).to_csv(os.path.join(DATA_DIR, "suppliers.csv"), index=False)

    inventory = generate_inventory(suppliers)
    pd.DataFrame(inventory).to_csv(os.path.join(DATA_DIR, "inventory.csv"), index=False)

    demand_df = generate_baseline_demand(days=30, base_demand=80)
    demand_df.to_csv(os.path.join(DATA_DIR, "baseline_demand.csv"), index=False)

    print(f"Synthetic data generated in {DATA_DIR}")

if __name__ == "__main__":
    main()
