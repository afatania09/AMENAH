<div align="center">

# AMENAH

### Adaptive Medication Estimation and Numerical Allocation Heuristic

**A computational research framework for smarter pharmacy inventory, demand forecasting and supply resilience.**

![Stage](https://img.shields.io/badge/stage-research%20design-7C3AED?style=for-the-badge)
![Domain](https://img.shields.io/badge/domain-pharmacy%20operations-0891B2?style=for-the-badge)
![Language](https://img.shields.io/badge/planned%20stack-Python-2563EB?style=for-the-badge)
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

> **Project status:** Concept and research design. No executable models, downloaded datasets, clinical validation or measured performance results are available yet.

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

## Illustrative decision framework

These hypothetical values demonstrate how policies might be compared. **They are not outputs of AMENAH or observed pharmacy performance.**

| Policy | Hypothetical stockout rate | Illustrative comparison |
|---|---:|---|
| Fixed reorder level | 12% | 🟥🟥🟥🟥🟥🟥 |
| Demand-adjusted reorder level | 8% | 🟧🟧🟧🟧 |
| Uncertainty-aware reorder level | 4% | 🟩🟩 |

Each square represents two percentage points. Real comparisons will use identical simulated scenarios for competing policies, include cost and waste trade-offs, and report uncertainty across multiple random seeds.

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

**Last updated: 27 December 2026 · 1 of 8 milestones documented**

`■□□□□□□□` **12.5% of milestone checklist** — not a measure of engineering effort or model readiness.

```mermaid
pie showData
    title Milestone checklist
    "Documented design" : 1
    "Remaining milestones" : 7
```

| Stage | Deliverable | Status |
|---|---|---|
| 01 | Define scope, architecture and proposal | 🟢 Documented |
| 02 | Build project scaffolding and tests | ⚪ Planned |
| 03 | Ingest and validate public data | ⚪ Planned |
| 04 | Build forecasting baselines | ⚪ Planned |
| 05 | Implement inventory policies | ⚪ Planned |
| 06 | Build Monte Carlo scenario engine | ⚪ Planned |
| 07 | Run benchmarking and sensitivity analysis | ⚪ Planned |
| 08 | Publish dashboard and research report | ⚪ Planned |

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

The structure above is a target, not a claim that these directories already exist.

## Planned technology

Python · pandas · NumPy · SciPy · statsmodels · scikit-learn · Plotly · Streamlit · pytest

## Responsible use

AMENAH is an independent research project for operational modelling, not a system for prescribing, dispensing, dosing, substituting medicines or making clinical decisions. It is not endorsed by the NHS or any pharmacist, pharmacy or regulator. Any eventual operational deployment would require appropriate permissions, security controls, domain stakeholder review and prospective validation.

---

<div align="center">

**Better forecasts. Better inventory decisions. More resilient supply.**

Research in development · Built for reproducibility and transparency

</div>
