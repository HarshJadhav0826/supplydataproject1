"""Excel planner: change the service level and the reorder decisions recalculate."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.formatting.rule import CellIsRule

ROOT = Path(__file__).resolve().parents[1]
s = pd.read_csv(ROOT / "outputs" / "sku_planning.csv")
po = pd.read_csv(ROOT / "data" / "purchase_orders.csv").dropna(subset=["received_date"])
sup = pd.read_csv(ROOT / "data" / "suppliers.csv")
wb = Workbook(); p = wb.active; p.title = "Reorder Planner"
o = wb.create_sheet("Supplier Scorecard"); d = wb.create_sheet("PO Data")

def head(ws, row):
    for c in ws[row]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E78")

p["A1"] = "Service level (edit)"; p["B1"] = 0.95; p["B1"].number_format = "0%"
p["B1"].fill = PatternFill("solid", fgColor="FFFF00"); p["B1"].font = Font(name="Arial", color="0000FF")
p["C1"] = "Z score"; p["D1"] = "=NORMSINV(B1)"; p["D1"].number_format = "0.00"
p.append([]); p.append(["SKU","ABC","XYZ","Avg weekly demand","Demand std dev","Avg lead (weeks)",
    "Lead std dev","Current stock","On order","Safety stock","Reorder point","Action"])
for i, x in enumerate(s.itertuples(), start=4):
    p.append([x.sku, x.abc, x.xyz, round(x.avg_demand,2), round(x.sd_demand,2), round(x.avg_lead_weeks,2),
              round(x.sd_lead_weeks,2), x.current_stock, x.on_order,
              f"=ROUNDUP($D$1*SQRT(F{i}*E{i}^2+D{i}^2*G{i}^2),0)", f"=ROUNDUP(D{i}*F{i}+J{i},0)",
              f'=IF(H{i}+I{i}<=K{i},"REORDER","OK")'])
last = len(s) + 3
p.conditional_formatting.add(f"L4:L{last}", CellIsRule(operator="equal", formula=['"REORDER"'], fill=PatternFill("solid", fgColor="F4B6B6")))
p["F1"] = "SKUs to reorder"; p["G1"] = f'=COUNTIF(L4:L{last},"REORDER")'
p.freeze_panes = "B4"

cols = ["po_id","supplier_id","ordered_qty","received_qty","defect_qty","promised_date","received_date"]
d.append(cols + ["otif"])
for i, row in enumerate(po[cols].itertuples(index=False), start=2):
    d.append(list(row) + [f"=IF(AND(G{i}<=F{i},D{i}>=C{i}),1,0)"])  # ISO text dates
# compare ISO dates as real dates
for i in range(2, len(po) + 2):
    for c in (6, 7):
        cell = d.cell(i, c); cell.value = pd.Timestamp(cell.value).date(); cell.number_format = "yyyy-mm-dd"
n = len(po) + 1
o.append(["Supplier ID","Supplier","OTIF %","Defect %","Rating"])
for i, x in enumerate(sup.itertuples(), start=2):
    o.append([x.supplier_id, x.supplier_name,
        f"=IFERROR(AVERAGEIF('PO Data'!$B$2:$B${n},A{i},'PO Data'!$H$2:$H${n}),0)",
        f"=IFERROR(SUMIF('PO Data'!$B$2:$B${n},A{i},'PO Data'!$E$2:$E${n})/SUMIF('PO Data'!$B$2:$B${n},A{i},'PO Data'!$D$2:$D${n}),0)",
        f'=IF(C{i}>=0.85,"Preferred",IF(C{i}>=0.7,"Watch","Improve"))'])
    o.cell(i,3).number_format = "0.0%"; o.cell(i,4).number_format = "0.0%"
o["G1"] = "Rating rule (assumed): Preferred at 85%+ OTIF, Watch at 70%+, otherwise Improve."
for ws in wb:
    for row in ws.iter_rows():
        for c in row:
            if c.coordinate != "B1" or ws is not p: c.font = Font(name="Arial")
    for c in "ABCDEFGHIJKL": ws.column_dimensions[c].width = 18
head(p, 3); head(o, 1); head(d, 1)
wb.save(ROOT / "excel" / "Supply_Chain_Planner.xlsx")
