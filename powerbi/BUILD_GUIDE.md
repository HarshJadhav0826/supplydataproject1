# Power BI build guide
1. Get data > Text/CSV: load the four CSV files in `data/`. Check that date columns have the Date type.
2. Relationships (one-to-many): products[sku] to inventory_weekly[sku] and purchase_orders[sku]; suppliers[supplier_id] to purchase_orders[supplier_id].
3. Do not also link suppliers to products, to avoid an ambiguous path.
4. Add the measures from `measures.dax`.
5. Page 1, Overview: cards for Fill Rate %, OTIF %, Lost Units; line of Fill Rate % by week; bar by category.
6. Page 2, Suppliers: table of supplier_name, OTIF %, Defect %, Received POs.
7. Page 3, Inventory: import `outputs/sku_planning.csv`; matrix of abc by xyz with SKU count.
