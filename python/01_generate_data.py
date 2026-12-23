"""Simulate 104 weeks of synthetic demand, inventory and purchase orders."""
from pathlib import Path
import numpy as np, pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
rng = np.random.default_rng(7)
weeks = pd.date_range("2024-01-01", periods=104, freq="W-MON")
# supplier: name, mean lead time (weeks), probability late, defect rate
sup = [("Apex Components",2,.08,.010), ("BlueRiver Traders",3,.20,.025), ("Crown Industries",2,.05,.008),
       ("Delta Supplies",4,.35,.040), ("Evergreen Mfg",3,.12,.015), ("Falcon Logistics",5,.25,.030)]
suppliers = pd.DataFrame([(f"S{i+1}", s[0]) for i, s in enumerate(sup)], columns=["supplier_id","supplier_name"])
products, inv, pos = [], [], []
for k in range(40):
    sku = f"SKU{k+1:03d}"
    s = int(rng.integers(0, 6)); name, lt, plate, defect = sup[s]
    base = float(rng.lognormal(4, .8)); cost = round(float(rng.lognormal(5.5, .9)), 2)
    noise = float(rng.choice([.1, .3, .7]))
    products.append((sku, f"S{s+1}", rng.choice(["Electrical","Mechanical","Packaging","Consumables"]), cost))
    stock, due = int(base * (lt + 3)), []
    for i, w in enumerate(weeks):
        for o in [o for o in due if o[0] <= i]:
            stock += o[1]
        due = [o for o in due if o[0] > i]
        season = 1.35 if w.month in (10, 11) else 1.0
        demand = max(0, int(round(base * season * rng.normal(1, noise))))
        sold = min(stock, demand); stock -= sold
        if stock + sum(o[1] for o in due) <= base * (lt + 1):  # current simple reorder rule
            qty = int(base * 4) + 1
            late = int(rng.integers(1, 4)) if rng.random() < plate else 0
            arrive = i + lt + late
            due.append((arrive, qty))
            done = arrive < len(weeks)
            pos.append((f"PO{len(pos)+1:05d}", sku, f"S{s+1}", w.date(), (w + pd.Timedelta(weeks=lt)).date(),
                        (w + pd.Timedelta(weeks=lt + late)).date() if done else None, qty,
                        (qty if rng.random() > plate / 2 else int(qty * .9)) if done else None,
                        int(rng.binomial(qty, defect)) if done else None))
        inv.append((sku, w.date(), demand, sold, stock))
DATA.mkdir(exist_ok=True)
suppliers.to_csv(DATA / "suppliers.csv", index=False)
pd.DataFrame(products, columns=["sku","supplier_id","category","unit_cost"]).to_csv(DATA / "products.csv", index=False)
pd.DataFrame(inv, columns=["sku","week","demand","units_sold","closing_stock"]).to_csv(DATA / "inventory_weekly.csv", index=False)
pd.DataFrame(pos, columns=["po_id","sku","supplier_id","order_date","promised_date","received_date",
    "ordered_qty","received_qty","defect_qty"]).astype({"received_qty":"Int64","defect_qty":"Int64"}).to_csv(DATA / "purchase_orders.csv", index=False)
print("POs:", len(pos))
