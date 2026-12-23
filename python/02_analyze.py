"""Load SQLite, score suppliers, classify SKUs (ABC-XYZ), set reorder points and test forecasts."""
from pathlib import Path
import sqlite3
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; DATA = ROOT / "data"; OUT = ROOT / "outputs"
(OUT / "charts").mkdir(parents=True, exist_ok=True)
t = {n: pd.read_csv(DATA / f"{n}.csv") for n in ["suppliers","products","inventory_weekly","purchase_orders"]}
with sqlite3.connect(DATA / "supply_chain.db") as con:
    for n, d in t.items():
        d.to_sql(n, con, if_exists="replace", index=False)
inv, po, pr = t["inventory_weekly"], t["purchase_orders"], t["products"]

r = po.dropna(subset=["received_date"]).copy()
r["on_time"] = r.received_date <= r.promised_date
r["in_full"] = r.received_qty >= r.ordered_qty
r["otif"] = r.on_time & r.in_full
r["lt"] = (pd.to_datetime(r.received_date) - pd.to_datetime(r.order_date)).dt.days / 7

s = inv.groupby("sku").agg(avg_demand=("demand","mean"), sd_demand=("demand","std"),
                           demand=("demand","sum"), current_stock=("closing_stock","last")).reset_index().merge(pr, on="sku")
s["annual_value"] = s.demand / 2 * s.unit_cost
s = s.sort_values("annual_value", ascending=False)
share = s.annual_value.cumsum().shift(fill_value=0) / s.annual_value.sum()
s["abc"] = np.select([share < .8, share < .95], ["A","B"], "C")
cv = s.sd_demand / s.avg_demand
s["xyz"] = np.select([cv <= .25, cv <= .5], ["X","Y"], "Z")
lt = r.groupby("sku").lt.agg(["mean","std"]).fillna(0)
s = s.join(lt.rename(columns={"mean":"avg_lead_weeks","std":"sd_lead_weeks"}), on="sku")
on_order = po[po.received_date.isna()].groupby("sku").ordered_qty.sum()
s["on_order"] = s.sku.map(on_order).fillna(0).astype(int)
s.to_csv(OUT / "sku_planning.csv", index=False)

# forecast backtest: one week ahead, last 13 weeks
wide = inv.pivot(index="week", columns="sku", values="demand")
actual = wide.iloc[-13:]
fc = {"4-week moving average": wide.rolling(4).mean().shift(1), "Same week last year": wide.shift(52),
      "Previous week": wide.shift(1)}
wape = {k: float((actual - v.iloc[-13:]).abs().sum().sum() / actual.sum().sum()) for k, v in fc.items()}

sc = r.groupby("supplier_id").agg(otif=("otif","mean"), lead=("lt","mean"), defects=("defect_qty","sum"), qty=("received_qty","sum"))
sc["defect_rate"] = sc.defects / sc.qty
sc = sc.join(t["suppliers"].set_index("supplier_id"))

def bar(series, title, ylabel, name):
    plt.figure(figsize=(8,4)); ax = series.plot.bar(rot=20 if len(series) < 8 else 0)
    ax.set_title(title); ax.set_ylabel(ylabel); ax.set_xlabel(""); plt.tight_layout()
    plt.savefig(OUT / "charts" / name, dpi=120); plt.close()
bar(sc.set_index("supplier_name").otif.sort_values() * 100, "Supplier on-time in-full", "%", "supplier_otif.png")
bar(s.groupby("abc").annual_value.sum() / 1e5, "Annual consumption value by ABC class", "INR lakh", "abc_value.png")

fill = inv.units_sold.sum() / inv.demand.sum()
out_weeks = (inv.units_sold < inv.demand).mean()
best = min(wape, key=wape.get)
worst, top = sc.otif.idxmin(), sc.otif.idxmax()
text = f"""# Findings (synthetic data)

- Fill rate: {fill:.1%}. SKU-weeks with a stockout: {out_weeks:.1%}.
- Overall supplier OTIF: {r.otif.mean():.1%}.
- Best supplier: {sc.supplier_name[top]} ({sc.otif[top]:.1%} OTIF). Weakest: {sc.supplier_name[worst]} ({sc.otif[worst]:.1%} OTIF, {sc.defect_rate[worst]:.1%} defects).
- Class A: {(s.abc=="A").sum()} of {len(s)} SKUs, {s[s.abc=="A"].annual_value.sum()/s.annual_value.sum():.0%} of consumption value.
- Forecast error (WAPE, last 13 weeks): {", ".join(f"{k} {v:.1%}" for k, v in wape.items())}. Lowest: {best}.
"""
(OUT / "findings.md").write_text(text); print(text)
