# Business Requirements Document (practice case)

## Problem
A distributor has stockouts, unreliable suppliers and no single view of performance.

## Objectives (proposed targets)
| Objective | Target |
|---|---|
| Fill rate | at least 97% |
| Supplier OTIF | at least 85% |
| Weekly forecast error (WAPE) | below 25% |

## Stakeholders
| Role | Needs |
|---|---|
| Procurement manager | Supplier scorecard |
| Inventory planner | Reorder list |
| Operations head | KPI dashboard |

## Scope
In: demand, inventory, purchase orders, supplier performance. Out: transport routing, warehouse layout, finance.

## Requirements
| ID | Requirement | Priority |
|---|---|---|
| FR1 | Show fill rate by category and month | Must |
| FR2 | Score suppliers on OTIF, lead time and defects | Must |
| FR3 | Flag SKUs at or below reorder point | Must |
| FR4 | Classify SKUs by value and demand variability | Should |
| FR5 | Compare forecast methods | Should |

## User stories and acceptance criteria
- As a planner, I want a reorder flag so that I can order in time. *Accepted when* stock plus open orders at or below the reorder point shows REORDER.
- As a procurement manager, I want supplier ratings so that I can review weak suppliers. *Accepted when* each supplier has OTIF, defect rate and a rating.
- As an operations head, I want one KPI page so that I can track targets. *Accepted when* fill rate and OTIF are visible with filters.

## Assumptions and risks
Data is synthetic. Lost sales are not backordered. A real rollout needs clean master data and user sign-off.
