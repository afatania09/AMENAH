# Prototype v0.1

Run from the repository root with Python 3.10+; no third-party packages required.

```sh
python -m unittest discover -s tests -v
python -m amenah demo --seed 42 --runs 100 --output demo.json
python -m amenah ingest input.csv monthly.csv --month-col month --product-col product --quantity-col quantity
python -m amenah backtest monthly.csv example_product --min-train 12
```

The generic CSV adapter accepts explicitly mapped columns (month, product identifier, numeric quantity). It aggregates the supplied scope, so filter the source before ingestion where required. The source must use a consistent unit. It has not yet been validated against an actual NHS extract. Missing months must be resolved explicitly. The demo runs on independent, artificial monthly forecast observations and daily stock scenarios; it does not convert NHS monthly totals into local daily demand.

The inventory model uses fixed reorder points and order-up-to targets, pack rounding, positive integer lead times and lost sales. All policies share simulated exogenous demand and lead-time draws. End-horizon outstanding orders are reported; purchase charges occur on order placement. Costs are arbitrary demonstration units. Percentiles describe simulated scenario dispersion and are not confidence intervals. Shelf-life, multiple products, capacity and budget constraints, actual shortage labels, clinical constraints and a dashboard remain future work. This prototype does not recommend clinical or real-world purchasing decisions.
