# Quick-Commerce Delivery SLA Diagnostic

**Program:** Applied AI & Data Intelligence  
**Institution:** Vishlesan i-Hub, IIT Patna  
**Batch:** WE-DA-EN-II-2608  
**Project:** Quick-Commerce Delivery SLA Diagnostic

---

## Project Objective

The objective of this project is to analyse quick-commerce delivery performance, measure compliance with the 10-minute delivery promise, identify high-risk operational segments and recommend areas for further investigation.

The analysis uses the supplied synthetic dataset. Blinkit is used only as the business scenario and is not the source of real company operational data.

## Dataset and Business Rules

- Analysis period: 2–29 November 2026.
- Cities: Bengaluru and Mumbai.
- Raw orders: 20,702.
- Stores: 16.
- Clusters: 8.
- Currency: INR.
- On-time delivery: `delivery_minutes <= 10`.
- Late delivery: `delivery_minutes > 10`.
- SLA target: 90% compliance in every city.
- Cancelled orders are retained in the cleaned dataset but excluded from delivered-order SLA calculations.

---

# A1 — Data Cleaning

The cleaning process was performed using `clean.py`.

### Cleaning steps

1. Loaded the raw orders and dark stores datasets.
2. Removed 240 exact duplicate rows.
3. Removed 30 test records where `customer_id == test_01`.
4. Merged city and cluster information using `store_id`.
5. Checked missing city and cluster values.
6. Saved the cleaned dataset as `orders_clean.csv`.

### Reconciliation output

```text
Raw rows: 20702
Exact duplicates removed: 240
Rows after deduplication: 20462
Test records removed: 30
Final cleaned rows: 20432
Missing city: 0
Missing cluster: 0
Unique stores: 16
```

The cleaned dataset contains 20,432 rows, including 19,772 delivered orders and 660 cancelled orders.

**Impact of cleaning decisions:** Removing duplicate records prevents repeated orders from distorting KPIs. Removing test records prevents non-operational records from affecting performance. Cancelled orders were retained for transparency but excluded from SLA calculations. City and cluster were added through the store mapping.

---

# A2 — KPI Definition and Calculation

### Primary KPI: SLA Compliance

| Field | Definition |
|---|---|
| Name | Delivery SLA Compliance |
| Definition | Percentage of delivered orders completed within 10 minutes |
| Question answered | Are deliveries meeting the 10-minute promise? |
| Formula | On-time delivered orders / Total delivered orders × 100 |
| Counted on | Delivered orders only |
| Cut by | City, week, cluster, category and day-part |
| Target | 90% |
| Starting point | 84.26% |
| Owner | Operations Team |
| Source | Cleaned orders dataset |

### Verified KPI output

```text
Delivered orders: 19772
On-time orders: 16659
Late orders: 3113
SLA compliance: 84.26%
```

### Boundary check

```text
Delivery time < 10 minutes: 16486
Delivery time = 10 minutes: 173
Delivery time <= 10 minutes: 16659
Compliance using < 10: 83.38%
Compliance using <= 10: 84.26%
```

The assignment's on-time rule uses `<= 10`, so orders delivered in exactly 10 minutes are counted as on-time.

---

# A3 — SQL and Pandas KPI Validation

SQL queries were executed using SQLite through `analysis.py`.

### Overall KPI

```text
delivered_orders  on_time_orders  late_orders  sla_compliance_pct
19772             16659           3113         84.26
```

### City-wise KPI

```text
city       delivered_orders  on_time_orders  compliance_pct
Bengaluru  9825              8343            84.92
Mumbai     9947              8316            83.60
```

Both cities are below the 90% SLA target.

### Weekly KPI

```text
week_number  delivered_orders  on_time_orders  compliance_pct
44           4936              4270            86.51
45           4960              4242            85.52
46           4935              4132            83.73
47           4941              4015            81.26
```

Compliance declined by 5.25 percentage points between week 44 and week 47.

SQL and pandas calculations were used to validate the overall and city-wise results.

---

# A4 — Stakeholder Analysis

The five stakeholders considered were:

1. Regional Operations Director
2. City Operations Heads
3. Dark-Store Managers
4. Finance Team
5. Data Team

The stakeholder interest-influence assessment, power-interest grid, quadrant actions and Ask/Need/Build analysis are documented in:

`stakeholder_analysis.md`

---

# B1 — Day-Part Analysis

Day-parts were defined as:

- Morning: 07–10
- Midday: 11–14
- Afternoon: 15–18
- Evening: 19–21
- Night: 22–23

### SQL results

```text
day_part  delivered_orders  late_orders  compliance_pct
Morning   3509              274          92.19
Midday    3253              240          92.62
Afternoon 3739              268          92.83
Evening   7387              2197         70.26
Night     1884              134          92.89
```

Evening is the weakest day-part, with 70.26% compliance.

---

# B2 — Cluster Analysis

Cluster late rates were calculated using SQL CTEs and `DENSE_RANK()` within each city.

### Cluster results

| City | Cluster | Delivered | Late | Late Rate | Rank |
|---|---|---:|---:|---:|---:|
| Bengaluru | Whitefield | 2478 | 633 | 25.54% | 1 |
| Bengaluru | Koramangala | 2473 | 289 | 11.69% | 2 |
| Bengaluru | Indiranagar | 2399 | 276 | 11.50% | 3 |
| Bengaluru | HSR Layout | 2475 | 284 | 11.47% | 4 |
| Mumbai | Lower Parel | 2534 | 420 | 16.57% | 1 |
| Mumbai | Andheri West | 2466 | 404 | 16.38% | 2 |
| Mumbai | Powai | 2460 | 402 | 16.34% | 3 |
| Mumbai | Bandra | 2487 | 405 | 16.28% | 4 |

Bengaluru Whitefield is the weakest cluster by late rate.

---

# B3 — Category Analysis

### Category-wise compliance

| Category | Delivered | On-time | Compliance |
|---|---:|---:|---:|
| Fruits & Vegetables | 3874 | 3102 | 80.07% |
| Ice Cream & Frozen | 2387 | 1983 | 83.07% |
| Personal Care & Household | 1877 | 1592 | 84.82% |
| Grocery & Staples | 5429 | 4645 | 85.56% |
| Dairy & Bakery | 2912 | 2503 | 85.95% |
| Snacks & Beverages | 3293 | 2834 | 86.06% |

The two weakest categories are Fruits & Vegetables and Ice Cream & Frozen.

### Evening versus other hours

| Category | City | Evening Compliance | Other Hours |
|---|---|---:|---:|
| Fruits & Vegetables | Bengaluru | 69.93% | 93.23% |
| Fruits & Vegetables | Mumbai | 53.38% | 84.37% |
| Ice Cream & Frozen | Bengaluru | 71.11% | 92.55% |
| Ice Cream & Frozen | Mumbai | 73.54% | 94.75% |

The category-level weakness is particularly visible during Evening deliveries.

---

# B4 — Excess Late Orders

Excess late orders were calculated as:

`Late orders - (Segment delivered orders × Overall late rate)`

The overall late rate is based on 3,113 late orders out of 19,772 delivered orders.

### Largest patterns

| Segment | Highest-risk group | Excess Late Orders |
|---|---|---:|
| Day-part | Evening | 1033.95 |
| Cluster | Bengaluru Whitefield | 242.85 |
| City × Category | Mumbai Fruits & Vegetables | 195.15 |

These results indicate that Evening, Whitefield and Mumbai Fruits & Vegetables are important investigation priorities.

---

# B5 — Confidence Interval Analysis

A 95% confidence interval was calculated using the difference in group means, sample standard deviations and standard error.

Formula:

`Gap = Mean of Group 1 - Mean of Group 2`

`SE = sqrt(s1²/n1 + s2²/n2)`

`95% CI = Gap ± 1.96 × SE`

### Results

| Comparison | Mean Gap (minutes) | 95% CI | Includes Zero |
|---|---:|---|---|
| Evening vs other day-parts | 2.08 | 2.00 to 2.15 | No |
| Whitefield vs other Bengaluru clusters | 1.59 | 1.47 to 1.70 | No |
| Mumbai Fruits & Vegetables vs other Mumbai categories | 1.33 | 1.20 to 1.45 | No |
| Ice Cream vs Grocery, all hours | 0.23 | 0.10 to 0.36 | No |
| Ice Cream vs Grocery, outside Evening | -0.11 | -0.25 to 0.02 | Yes |

The first four comparisons show intervals excluding zero. The outside-Evening Ice Cream versus Grocery comparison includes zero, so it does not provide clear evidence of a difference under this method.

---

# C — Dashboard Specification

The dashboard design is documented in `dashboard_spec.md`.

It specifies five worksheets, a City filter, a Top-N parameter with default 5 and range 3–8, and a cluster chart ranked by excess late orders.

The design includes:
- 90% SLA target reference.
- Evening compliance annotation at 70.26%.
- Evening risk highlighting.
- Recommended layout: 1200 × 768.
- Daily refresh recommendation.

The dashboard is a specification document, not a fully implemented interactive dashboard. The detailed worksheet design, filters, parameters, annotations and refresh recommendations are provided in `dashboard_spec.md`.

---

# D — AI-Assisted Analysis and Pipeline

## D1 — AI Analysis Prompt

The structured AI analysis prompt is documented in `d1_prompt.md`. It defines the task, dataset context, business rules, constraints and required output format.

## D2 — AI Output Audit

Eight AI-generated claims were checked against the cleaned dataset and SQL/Pandas results. Incorrect figures, unsupported causal explanations and misleading interpretations were corrected. Full evidence is documented in `d2_ai_audit.md`.

## D3 — Reproducible Pipeline

The pipeline is implemented in `pipeline.py`.

It includes:
- `clean(raw, stores)`
- `check(raw, clean)`
- `summarize(clean)`

The pipeline checks row reconciliation, missing city and cluster values, overall SLA compliance, city-wise compliance and the worst-performing cluster.

Run using:

```bash
python make_data.py
python clean.py
python pipeline.py
```

## E — Decisions, Communication and Validation

### E1 — Decision Memo

`e1_decision_memo.md` summarises the operational decision, supporting evidence, recommendations, owners, timelines and limitations.

### E2 — Manager Explainer

`e2_manager_explainer.md` explains SLA compliance, average delivery time and confidence intervals in simple operational language.

### E3 — Additional Analysis

`e3_evening_analysis.md` analyses the weekly Evening order share and Evening compliance compared with other hours.

Evening order share increased from 35.09% in week 44 to 40.60% in week 47, while Evening compliance declined from 75.81% to 64.91%.

This is an observed association and does not establish causation.

### E4 — AI Usage Log

`e4_ai_usage_log.md` records AI tools used, tasks, prompt summaries, corrections and manual validation.

### E5 — Submission Checklist

`e5_submission_checklist.md` contains the final repository and submission checks.

---

## Repository Structure

```text
Quick-Commerce-Delivery-SLA/
│
├── README.md
├── make_data.py
├── clean.py
├── pipeline.py
├── analysis.py
├── orders_raw.csv
├── orders_clean.csv
├── dark_stores.csv
├── stakeholder_analysis.md
├── d1_prompt.md
├── d2_ai_audit.md
├── dashboard_spec.md
├── e1_decision_memo.md
├── e2_manager_explainer.md
├── e3_evening_analysis.md
├── e4_ai_usage_log.md
├── e5_submission_checklist.md
│
└── sql/
    ├── a3_kpi.sql
    ├── b1_daypart.sql
    ├── b2_cluster.sql
    └── b4_excess_late.sql
```

## Conclusion

The overall delivery SLA compliance is 84.26%, below the 90% target. Evening deliveries are the clearest operational risk, with Bengaluru Whitefield and Mumbai Fruits & Vegetables also requiring investigation.

The findings identify where operational attention should be focused. The available dataset does not establish the root cause of delays, so further investigation is required before implementing corrective actions.
