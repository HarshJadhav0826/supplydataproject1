# Replenishment process

## As-is
```mermaid
flowchart LR
A[Planner checks stock] --> B{Below a rough limit?}
B -- Yes --> C[Raise fixed-size PO] --> D[Wait for supplier] --> E[Receive goods]
B -- No --> A
```

## To-be
```mermaid
flowchart LR
A[Weekly data refresh] --> B[Calculate reorder point] --> C{Stock + open orders at or below it?}
C -- Yes --> D[Planner reviews] --> E[Raise PO] --> F[Track OTIF] --> G[Supplier review]
C -- No --> A
```
