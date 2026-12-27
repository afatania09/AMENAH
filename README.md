<div align="center">

# AMENAH

### Adaptive Medication Estimation and Numerical Allocation Heuristic

**A computational research framework for smarter pharmacy inventory, demand forecasting and supply resilience.**

![Stage](https://img.shields.io/badge/stage-executable%20prototype-7C3AED?style=for-the-badge)
![Domain](https://img.shields.io/badge/domain-pharmacy%20operations-0891B2?style=for-the-badge)
![Language](https://img.shields.io/badge/stack-Python-2563EB?style=for-the-badge)
![Data](https://img.shields.io/badge/data-public%20%2B%20synthetic-059669?style=for-the-badge)

[Research vision](#research-vision) · [Architecture](#system-architecture) · [Data](#data-strategy) · [Mathematics](#mathematical-framework) · [Progress](#development-roadmap)

</div>

---

## Research vision

Inspired by the dedication and hard work of community pharmacists, AMENAH explores how forecasting, uncertainty modelling and mathematical optimisation could support the operational decisions behind reliable medication supply.

The objective is to investigate whether a transparent, reproducible decision-support framework can reduce stockouts, excess inventory and waste while balancing the practical constraints of community pharmacy.

| 📈 Forecast | 📦 Optimise | 🛡️ Stress-test |
| :--- | :--- | :--- |
| Estimate future demand and uncertainty | Calculate candidate replenishment and safety-stock policies | Simulate supply disruptions, demand shocks and delays |

> **Project status:** Executable offline research prototype v0.1. The forecasting baselines, generic CSV ingestion and paired synthetic inventory simulation are implemented and locally tested. No real NHS extract has been ingested, and no clinical or operational validation has been performed.

## System architecture

```mermaid
flowchart LR
    A["Public NHS<br/>prescribing data"] --> D["Data validation<br/>and harmonisation"]
    B["Public dispensing<br/>statistics"] --> D
    C["Synthetic stock<br/>and supplier data"] --> D
    D --> E["Forecasting engine"]
    E --> F["Demand distribution<br/>and uncertainty"]
    F --> G["Inventory optimisation"]
    F --> H["Monte Carlo simulation"]
    G --> H
    H --> I["Policy evaluation"]
    I --> J["Research dashboard<br/>and reproducible reports"]
    I -. "Refine assumptions" .-> E
    classDef source fill:#0E7490,stroke:#67E8F9,color:#FFFFFF
    classDef data fill:#2563EB,stroke:#93C5FD,color:#FFFFFF
    classDef model fill:#7C3AED,stroke:#C4B5FD,color:#FFFFFF
    classDef output fill:#047857,stroke:#6EE7B7,color:#FFFFFF
    class A,B,C source
    class D data
    class E,F,G,H model
    class I,J output
```

### Research modules

| Module | Proposed approach | Outputs |
|---|---|---|
| **01 · Data pipeline** | Schema checks, product identifiers, unit consistency, missing-data handling | Versioned analytical tables |
| **02 · Demand forecasting** | Seasonal naïve, moving average, exponential smoothing; later intermittent-demand and ML models | Point forecasts and prediction intervals |
| **03 · Inventory policy** | Reorder-point and order-up-to policies, constrained optimisation | Simulated replenishment quantities |
| **04 · Supply risk** | Probabilistic lead times, scenario analysis and Monte Carlo | Estimated stockout risk under assumptions |
| **05 · Evaluation** | Rolling-origin validation and policy backtesting | Error, fill rate, stockout frequency, cost and waste |
| **06 · Reporting** | Python visualisation and Streamlit dashboard | Transparent charts and scenario comparisons |

## Data strategy

| Dataset | Intended use | Important limitation |
|---|---|---|
| [NHSBSA English Prescribing Dataset with SNOMED codes](https://opendata.nhsbsa.net/dataset/english-prescribing-dataset-epd-with-snomed-code) | Historical monthly prescribing patterns and aggregate demand proxies | Prescriber-level data is not the same as a particular pharmacy's sales or demand. |
| [NHSBSA Pharmacy and Appliance Contractor Dispensing Data](https://opendata.nhsbsa.net/dataset/pharmacy-and-appliance-contractor-dispensing-data) | Dispensing activity context | Review the published schema before assuming medicine-level granularity. |
| [NHS Dictionary of Medicines and Devices (dm+d)](https://www.nhsbsa.nhs.uk/pharmacies-gp-practices-and-appliance-contractors/nhs-dictionary-medicines-and-devices-dmd) | Standard product identification | Check access and reuse terms for each component. |
| [NHSBSA Drug Tariff](https://www.nhsbsa.nhs.uk/pharmacies-gp-practices-and-appliance-contractors/drug-tariff) | Reimbursement and tariff context | Tariff values are not necessarily acquisition costs. |
| Synthetic inventory and supplier scenarios | On-hand inventory, pack sizes, order deliveries, expiry and lead times | Artificial observations; not evidence about any actual pharmacy. |

**Data rules:** Record source, release date, schema, licence and transformations for every dataset. Distinguish items, quantities, packs and costs explicitly. Do not collect patient-level information or confidential pharmacy records. Do not commit raw restricted data.

```mermaid
flowchart TD
    R["Raw public data"] --> V{"Schema and unit checks"}
    V -->|Pass| N["Normalised monthly series"]
    V -->|Fail| Q["Quarantine and review"]
    N --> T["Chronological train / validation / test split"]
    T --> M["Model fitting and backtesting"]
    S["Seeded synthetic scenario generator"] --> I["Inventory simulation"]
    M --> I
    classDef cyan fill:#0E7490,stroke:#67E8F9,color:#FFFFFF
    classDef green fill:#047857,stroke:#6EE7B7,color:#FFFFFF
    classDef purple fill:#7C3AED,stroke:#C4B5FD,color:#FFFFFF
    classDef amber fill:#B45309,stroke:#FCD34D,color:#FFFFFF
    class R,N,T cyan
    class V,M purple
    class Q amber
    class S,I green
```

## Mathematical framework

### 1. Demand estimation

For a product indexed by $i$ and a time period $t$, let $D_{i,t}$ denote demand in a consistently defined unit. Forecasts will estimate both the expected demand and its uncertainty:

$$
\widehat D_{i,t+h}=\mathbb{E}[D_{i,t+h}\mid\mathcal{F}_t]
$$

Candidate models will be compared against simple baselines using time-ordered validation, with forecast horizons matching the relevant data frequency.

### 2. Replenishment policy

For lead-time demand $D_L$, an illustrative reorder point at cycle-service target $\alpha$ is

$$
r=Q_{\alpha}(D_L).
$$

Under a normal approximation, this becomes

$$
r\approx\mu_L+z_{\alpha}\sigma_L.
$$

The normal approximation is not assumed appropriate for intermittent or highly skewed demand. Inventory position includes on-hand stock plus outstanding orders, less backorders where applicable.

### 3. Inventory optimisation

The proposed objective balances ordering, holding, shortage and expiry costs:

$$
\min_{\pi}\;\mathbb{E}\left[\sum_{t=1}^{T}\left(c_h I_t+c_s U_t+c_w W_t+c_o\mathbf{1}_{q_t>0}+c_p q_t\right)\right]
$$

subject to non-negative order quantities, stock-flow conservation, package multiples, capacity and budget constraints. Here $\pi$ is the ordering policy, $I_t$ remaining inventory, $U_t$ unmet demand, $W_t$ expired units and $q_t$ order quantity. Costs are scenario inputs until appropriate operational data are available.

### 4. Simulation loop

```mermaid
flowchart TD
    A["Set starting stock and assumptions"] --> B["Sample demand and supplier lead time"]
    B --> C["Receive scheduled deliveries"]
    C --> D["Fulfil demand from stock"]
    D --> E["Account for unmet demand and expiry"]
    E --> F["Apply replenishment policy"]
    F --> G{"More periods?"}
    G -->|Yes| B
    G -->|No| H["Calculate service, cost and waste metrics"]
    classDef blue fill:#1D4ED8,stroke:#93C5FD,color:#FFFFFF
    classDef purple fill:#7C3AED,stroke:#C4B5FD,color:#FFFFFF
    classDef green fill:#047857,stroke:#6EE7B7,color:#FFFFFF
    class A,B,C blue
    class D,E,F,G purple
    class H green
```

## 🧪 First experimental results

**Synthetic only — not real pharmacy outcomes.** The reproducible experiment uses seed 42, 36 artificial monthly demand observations (12 rolling holdout periods), and 100 independent 90-day artificial inventory scenarios shared across all policies.

### Forecast accuracy

| Model | MAE (synthetic monthly units) | Relative error bar |
|---|---:|---|
| Seasonal naïve | 12.75 | 🟩🟩🟩🟩🟩🟩 |
| Naïve | 18.08 | 🟦🟦🟦🟦🟦🟦🟦🟦🟦 |
| Exponential smoothing | 18.86 | 🟦🟦🟦🟦🟦🟦🟦🟦🟦 |
| Moving average | 20.92 | 🟦🟦🟦🟦🟦🟦🟦🟦🟦🟦 |

Each block represents approximately two MAE units; lower is better. Seasonal patterns were deliberately included in the generator, so these results do not establish superiority on NHS data.

### Inventory policy performance

| Policy | Mean fill rate | Periods with unmet demand | Mean stock | Mean scenario cost* |
|---|---:|---:|---:|---:|
| Fixed (16, 48) | 83.76% | 20.29% | 15.78 | 1,370.47 |
| Higher buffer (32, 64) | 96.56% | 5.48% | 27.08 | 1,122.25 |
| Large buffer (48, 80) | 99.62% | 0.68% | 42.12 | 1,188.20 |

*Arbitrary synthetic cost units, not pounds or actual expenses. Policy pairs are (reorder point, order-up-to level) in synthetic units. Higher buffers improve service under these assumptions but require more working stock.

```mermaid
flowchart LR
    A["Fixed buffer<br/>83.76% fill rate"] --> B["Higher buffer<br/>96.56% fill rate"]
    B --> C["Large buffer<br/>99.62% fill rate"]
    classDef a fill:#B45309,stroke:#FCD34D,color:#FFF
    classDef b fill:#2563EB,stroke:#93C5FD,color:#FFF
    classDef c fill:#047857,stroke:#6EE7B7,color:#FFF
    class A a
    class B b
    class C c
```

[Reproducible JSON results](experiments/synthetic_baseline_seed42.json) · [Prototype documentation](docs/prototype.md)

## Quick start

Python 3.10+; no external dependencies for this prototype.

```bash
git clone https://github.com/afatania09/AMENAH.git
cd AMENAH
python -m unittest discover -s tests -v
python -m amenah demo --seed 42 --runs 100 --output demo.json
```

**Local verification:** 11 unit tests passed on Python 3.12.16. The demo completed with the recorded seed and run count.

## Evaluation framework

| Metric | Purpose |
|---|---|
| MAE / WAPE | Forecast accuracy, with zero-demand safeguards |
| Prediction interval coverage | Calibration of demand uncertainty |
| Fill rate | Share of demand units fulfilled immediately |
| Stockout frequency | Proportion of periods experiencing unmet demand |
| Average inventory | Working-capital and storage burden |
| Expiry and waste | Simulated units lost to expiration |
| Total relevant cost | Compare operational trade-offs across policies |

Results must distinguish historical forecasting tests from synthetic inventory experiments. No supervised real-world shortage prediction claim will be made without suitable shortage labels.

## Development roadmap

**Last updated: 27 December 2026 · 5 of 8 prototype milestones reached**

`■■■■■□□□` **62.5% of the prototype milestone checklist**, not production readiness.

```mermaid
pie showData
    title Prototype milestone checklist
    "Reached at prototype level" : 5
    "Remaining" : 3
```

| Stage | Deliverable | Status |
|---|---|---|
| 01 | Define scope, architecture and proposal | 🟢 Documented |
| 02 | Build project scaffolding and tests | 🟢 Implemented and tested |
| 03 | Ingest and validate public data | 🟡 Generic adapter implemented; actual NHS extract pending |
| 04 | Build forecasting baselines | 🟢 Synthetic tests passed |
| 05 | Implement inventory policies | 🟢 Fixed policies implemented and tested |
| 06 | Build Monte Carlo scenario engine | 🟢 Basic paired synthetic engine tested |
| 07 | Run benchmarking and sensitivity analysis | 🟡 Preliminary synthetic benchmark recorded; robust validation pending |
| 08 | Publish dashboard and research report | ⚪ Planned |

Prototype milestones are reached at a limited research scope; the full mathematical objective, expiry, multi-product constraints, automated optimisation, real data and end-to-end validation remain to be implemented.

## Proposed repository structure

```text
AMENAH/
├── README.md
├── data/              # Data documentation; not confidential raw data
├── src/               # Forecasting, optimisation and simulation
├── configs/           # Reproducible experiment settings
├── notebooks/         # Exploratory research
├── tests/             # Unit and integration tests
├── experiments/       # Backtests and scenario definitions
├── dashboard/         # Interactive research interface
└── docs/              # Methods, assumptions and research reports
```

The executable package currently resides in `amenah/`, with `tests/`, `experiments/` and `docs/` populated. The remaining directories above are proposed.

## Planned technology

Python · pandas · NumPy · SciPy · statsmodels · scikit-learn · Plotly · Streamlit · pytest

## Responsible use

AMENAH is an independent research project for operational modelling, not a system for prescribing, dispensing, dosing, substituting medicines or making clinical decisions. It is not endorsed by the NHS or any pharmacist, pharmacy or regulator. Any eventual operational deployment would require appropriate permissions, security controls, domain stakeholder review and prospective validation.

---

<div align="center">

**Better forecasts. Better inventory decisions. More resilient supply.**

Research in development · Built for reproducibility and transparency

</div>
