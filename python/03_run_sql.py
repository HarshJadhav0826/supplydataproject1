from pathlib import Path
import sqlite3, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "outputs" / "sql_results"; out.mkdir(parents=True, exist_ok=True)
with sqlite3.connect(ROOT / "data" / "supply_chain.db") as con:
    for block in (ROOT / "sql" / "analysis_queries.sql").read_text().split("-- name: ")[1:]:
        name, q = block.split("\n", 1)
        res = pd.read_sql(q, con); res.to_csv(out / f"{name.strip()}.csv", index=False)
        print(f"\n{name}\n{res.head(10).to_string(index=False)}")
