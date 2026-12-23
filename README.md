# Supply Chain Performance Analytics

A portfolio project for **business analyst, data analyst and supply chain analyst** roles, using SQL, Python, Excel and Power BI.

> All data is **simulated**. Results show the method and are not real business outcomes.

## Problem
A distributor faces stockouts and uneven supplier performance. Which suppliers need action, and which SKUs should be reordered?

## Results
| KPI | Result | Proposed target |
|---|---|---|
| Fill rate | 95.3% | 97% |
| Supplier OTIF | 77.2% | 85% |
| Forecast WAPE (4-week moving average) | 37.3% | below 25% |

- Delta Supplies is the weakest supplier: 53.1% OTIF and 4.1% defects. Crown Industries leads with 94.1% OTIF.
- 15 of 40 SKUs (class A) make up 81% of consumption value.
- The Excel planner flags 15 SKUs for reorder at a 95% service level.

**Recommendations:** agree an improvement plan with Delta Supplies, replace the fixed reorder rule with calculated reorder points (starting with class A), and improve the forecast with seasonal factors. The benefit of these changes has not been simulated.

![Supplier OTIF](outputs/charts/supplier_otif.png)

## What each role can show
| Role | Files |
|---|---|
| Business analyst | `business_analysis/` (requirements, user stories, process map, KPIs) |
| Data analyst | `python/`, `sql/`, `powerbi/` |
| Supply chain analyst | ABC-XYZ, safety stock, reorder points, supplier scorecard in `excel/` |

## How to run
```bash
pip install -r requirements.txt
python python/01_generate_data.py
python python/02_analyze.py
python python/03_run_sql.py
python python/04_build_excel.py
```

## Power BI
Open the `.pbip` file in `powerbi/` (see [OPEN_DASHBOARD.md](powerbi/OPEN_DASHBOARD.md)). [BUILD_GUIDE.md](powerbi/BUILD_GUIDE.md) explains how to build it by hand.

## Limitations
Safety stock assumes roughly normal demand and ignores the review period, and seasonality is not modelled in the reorder points.
