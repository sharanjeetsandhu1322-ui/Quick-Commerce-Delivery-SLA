
## Quick-Commerce Delivery SLA Diagnostic

Program: Applied AI & Data Intelligence
Institution: Vishlesan i-Hub, IIT Patna
Batch: WE-DA-EN-II-2608
Project: Quick-Commerce Delivery SLA Diagnostic
Decision output: Diagnosis of the top three delivery bottleneck patterns for a regional operations review.
Project Objective

Analyse quick-commerce delivery performance, measure compliance with the 10-minute delivery promise, identify high-risk operational segments and recommend areas for further investigation.

The dataset is synthetic. Blinkit is used only as the business scenario; the figures are not real Blinkit operational data.
Dataset and Business Rules

    Analysis period: 2–29 November 2026.
    Cities: Bengaluru and Mumbai.
    Raw rows: 20,702.
    Network: 16 dark stores across 8 clusters.
    Currency: INR.
    On-time: delivery_minutes <= 10.
    Late: delivery_minutes > 10.
    SLA target: 90% in every city.
    Cancelled orders remain in the cleaned dataset but are excluded from delivered-order SLA calculations.
    Checkpoint after cleaning: 20,432 rows, including 19,772 delivered and 660 cancelled orders.

## A1 — Data Cleaning

Cleaning was performed in clean.py using pandas.
Steps

    Loaded orders_raw.csv and dark_stores.csv.
    Removed 240 exact duplicate rows.
    Removed 30 test records where customer_id == 'test_01'.
    Merged the authoritative city and cluster from dark_stores.csv using store_id.
    Checked missing city and cluster values and the number of unique stores.
    Saved the result as orders_clean.csv.

Reconciliation output
Raw rows: 20702
Exact duplicates removed: 240
Rows after deduplication: 20462
Test records removed: 30
Final cleaned rows: 20432
Missing city: 0
Missing cluster: 0
Unique stores: 16

The cleaned dataset contains 20,432 rows: 19,772 delivered and 660 cancelled.
Impact if a cleaning step were skipped

    If exact duplicates were not removed, repeated records would inflate order counts and distort compliance.
    If test records were retained, non-operational test orders would contaminate performance metrics.
    If city were not replaced using the store mapping, spelling variants such as mumbai or Bangalore could split city-level results incorrectly.
    If the cluster mapping were not added, cluster-level segmentation and ranking could not be performed reliably.
    If cancelled orders were included in the SLA denominator, compliance would be calculated against orders with no completed delivery time.

## A2 — SLA Compliance KPI Card
Field	Definition
Name	Delivery SLA Compliance
Definition	Percentage of delivered orders completed within 10 minutes
Question Answered	Are delivered orders meeting the 10-minute promise?
Formula	On-time delivered orders ÷ total delivered orders × 100
Counted On	Delivered orders only
Cut By	City, week, cluster, category and day-part
Target	90% in every city
Starting Point	84.26% overall
Owner	Operations Team
Source	Cleaned orders dataset
Verified overall KPI
Delivered orders: 19772
On-time orders: 16659
Late orders: 3113
SLA compliance: 84.26%
Boundary check
Delivery time < 10 minutes: 16486
Delivery time = 10 minutes: 173
Delivery time <= 10 minutes: 16659
Compliance using < 10: 83.38%
Compliance using <= 10: 84.26%

The published definition is <= 10 because the assignment explicitly defines an order delivered in exactly 10 minutes as on time. The symbol matters: 173 orders sit exactly at 10 minutes and are included only when the inclusive rule is used.
## A3 — Baseline in SQL and Pandas

The cleaned dataset was loaded into SQLite through analysis.py. Queries are stored in the sql/ folder.
Overall SQL result
delivered_orders  on_time_orders  late_orders  sla_compliance_pct
19772             16659           3113         84.26
City-wise SQL result
city       delivered_orders  on_time_orders  compliance_pct
Bengaluru  9825              8343            84.92
Mumbai     9947              8316            83.60

Both cities are below the 90% target.
Weekly SQL result

STRFTIME('%W', order_ts) returns week-of-year values 44 to 47 for this dataset. These correspond to study weeks 1 to 4.
week_number  delivered_orders  on_time_orders  compliance_pct
44           4936              4270            86.51
45           4960              4242            85.52
46           4935              4132            83.73
47           4941              4015            81.26

Compliance declined by 5.25 percentage points from study week 1 to study week 4.
SQL and pandas agreement

The overall and city-wise figures were independently reproduced in pandas and compared with the SQLite results. The verified figures agree:

    Overall: 19,772 delivered, 16,659 on time, 84.26%.
    Bengaluru: 9,825 delivered, 8,343 on time, 84.92%.
    Mumbai: 9,947 delivered, 8,316 on time, 83.60%.

## A4 — Stakeholder Analysis

### Stakeholder Interest and Influence

| Stakeholder | Main interest | Influence |
|---|---|---|
| Regional Operations Director | Overall SLA performance across cities | High |
| City Operations Heads | City-level delivery performance | High |
| Dark-Store Managers | Store and cluster-level delays | Medium |
| Finance Team | Cost of late deliveries and operational efficiency | Medium |
| Data Team | Accurate analysis and reporting | Medium |

### Power–Interest Grid and Actions

- **High power / high interest:** Regional Operations Director and City Operations Heads. Action: Manage closely and involve in key decisions.
- **High power / lower interest:** Finance Team. Action: Keep satisfied with cost and performance updates.
- **Lower power / high interest:** Dark-Store Managers and Data Team. Action: Keep informed and involve in analysis and improvement work.
- **Low power / low interest:** No major stakeholder identified currently. Action: Monitor when required.

### Ask / Need / Build

| Stakeholder | Ask | Need | Build |
|---|---|---|---|
| Regional Operations Director | Are all cities meeting the 90% SLA target? | Overall and city-wise SLA performance | Executive SLA dashboard |
| City Operations Heads | Which city needs improvement? | City and weekly performance comparison | City performance report |
| Dark-Store Managers | Which clusters have the highest delays? | Cluster-level late-delivery details | Cluster performance report |
| Finance Team | What is the operational cost impact? | Late-delivery and cost analysis | Cost impact summary |
| Data Team | Are the calculations accurate? | Clean data and verified SQL results | Reproducible analysis pipeline |

**Need sentence:** The Regional Operations Director needs to review overall and city-wise SLA performance weekly so that operational priorities can be set against the 90% target.

---

## B1 — Day-Part Analysis (SQL)

Day-parts were created from the hour in order_ts, using the assignment's boundaries:

    Morning: 07–10
    Midday: 11–14
    Afternoon: 15–18
    Evening: 19–21
    Night: 22–23

SQL results
day_part   delivered_orders  late_orders  compliance_pct
Morning    3509              274          92.19
Midday     3253              240          92.62
Afternoon  3739              268          92.83
Evening    7387              2197         70.26
Night      1884              134          92.89

Evening is the clear outlier at 70.26% compliance, while every other day-part is above 92%.
## B2 — Dark-Store Cluster Analysis (SQL)

Clusters were ranked within each city using a CTE and `DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate_pct DESC)`.

| City | Cluster | Delivered Orders | Late Orders | Late Rate | Compliance | Rank |
|---|---|---:|---:|---:|---:|---:|
| Bengaluru | Whitefield | 2478 | 633 | 25.54% | 74.46% | 1 |
| Bengaluru | Koramangala | 2473 | 289 | 11.69% | 88.31% | 2 |
| Bengaluru | Indiranagar | 2399 | 276 | 11.50% | 88.50% | 3 |
| Bengaluru | HSR Layout | 2475 | 284 | 11.47% | 88.53% | 4 |
| Mumbai | Lower Parel | 2534 | 420 | 16.57% | 83.43% | 1 |
| Mumbai | Andheri West | 2466 | 404 | 16.38% | 83.62% | 2 |
| Mumbai | Powai | 2460 | 402 | 16.34% | 83.66% | 3 |
| Mumbai | Bandra | 2487 | 405 | 16.28% | 83.72% | 4 |

Bengaluru Whitefield stands apart: its 25.54% late rate is much higher than the other Bengaluru clusters, which range from 11.47% to 11.69%. Mumbai's ranks are mathematically valid but the rates are tightly grouped (16.28%–16.57%), so the small rank differences should not be treated as a meaningful operational separation without further evidence.
## B3 — Product Category Analysis (Pandas)

### Category-wise Compliance

| Category | Delivered Orders | On-time Orders | Compliance |
|---|---:|---:|---:|
| Fruits & Vegetables | 3874 | 3102 | 80.07% |
| Ice Cream & Frozen | 2387 | 1983 | 83.07% |
| Personal Care & Household | 1877 | 1592 | 84.82% |
| Grocery & Staples | 5429 | 4645 | 85.56% |
| Dairy & Bakery | 2912 | 2503 | 85.95% |
| Snacks & Beverages | 3293 | 2834 | 86.06% |

The two weakest categories are Fruits & Vegetables and Ice Cream & Frozen.

### Weakest Categories by City and Time

| Category | City | Evening Compliance | Other-hours Compliance |
|---|---|---:|---:|
| Fruits & Vegetables | Bengaluru | 69.93% | 93.23% |
| Fruits & Vegetables | Mumbai | 53.38% | 84.37% |
| Ice Cream & Frozen | Bengaluru | 71.11% | 92.55% |
| Ice Cream & Frozen | Mumbai | 73.54% | 94.75% |

Both categories perform worse in Evening than in other hours in both cities. The weakness therefore persists across the city split, but is particularly concentrated in Evening; this suggests the time-of-day pattern is an important part of the category result and does not establish a product-handling cause.
## B4 — Top Three Bottleneck Patterns

The impact measure is:

Excess late orders = segment late orders − (segment delivered orders × overall late rate)

The overall late rate is 3113 / 19772 (approximately 15.74%).
### Day-part — All Segments

| Segment | Delivered Orders | Late Orders | Excess Late Orders |
|---|---:|---:|---:|
| Evening | 7387 | 2197 | 1033.95 |
| Night | 1884 | 134 | -162.63 |
| Midday | 3253 | 240 | -272.17 |
| Morning | 3509 | 274 | -278.47 |
| Afternoon | 3739 | 268 | -320.69 |

### Cluster — All Segments

| City | Cluster | Delivered Orders | Late Orders | Excess Late Orders |
|---|---|---:|---:|---:|
| Bengaluru | Whitefield | 2478 | 633 | 242.85 |
| Mumbai | Lower Parel | 2534 | 420 | 21.03 |
| Mumbai | Andheri West | 2466 | 404 | 15.74 |
| Mumbai | Powai | 2460 | 402 | 14.69 |
| Mumbai | Bandra | 2487 | 405 | 13.43 |
| Bengaluru | Koramangala | 2473 | 289 | -100.36 |
| Bengaluru | Indiranagar | 2399 | 276 | -101.71 |
| Bengaluru | HSR Layout | 2475 | 284 | -105.68 |

### City × Category — All Segments

| City | Category | Delivered Orders | Late Orders | Excess Late Orders |
|---|---|---:|---:|---:|
| Mumbai | Fruits & Vegetables | 1968 | 505 | 195.15 |
| Bengaluru | Ice Cream & Frozen | 1176 | 213 | 27.84 |
| Mumbai | Ice Cream & Frozen | 1211 | 191 | 0.33 |
| Bengaluru | Dairy & Bakery | 1451 | 225 | -3.45 |
| Mumbai | Personal Care & Household | 934 | 143 | -4.05 |
| Bengaluru | Personal Care & Household | 943 | 142 | -6.47 |
| Bengaluru | Grocery & Staples | 2704 | 404 | -21.73 |
| Bengaluru | Snacks & Beverages | 1645 | 231 | -28.00 |
| Mumbai | Snacks & Beverages | 1648 | 228 | -31.47 |
| Bengaluru | Fruits & Vegetables | 1906 | 267 | -33.09 |
| Mumbai | Dairy & Bakery | 1461 | 184 | -46.03 |
| Mumbai | Grocery & Staples | 2725 | 380 | -49.04 |

Largest pattern from each required family
Family	Segment	Delivered orders	Late orders	Compliance	Excess late orders
Day-part	Evening	7387	2197	70.26%	1033.95
Cluster	Bengaluru — Whitefield	2478	633	74.46%	242.85
City × Category	Mumbai — Fruits & Vegetables	1968	505	74.34%	195.15

Rank 1 — Evening: Evening has 7,387 delivered orders and only 70.26% compliance, creating approximately 1,033.95 excess late orders against the network-wide late-rate benchmark. Hypothesis: concentrated evening demand may put pressure on store preparation or dispatch capacity; the dataset does not contain staffing or capacity data to test this.

Rank 2 — Bengaluru Whitefield: Whitefield has 2,478 delivered orders, 74.46% compliance and 242.85 excess late orders against the overall late-rate benchmark. Hypothesis: its delivery-distance profile may contribute to longer delivery times; distance is not proof of the cause and needs separate testing.

Rank 3 — Mumbai Fruits & Vegetables: This segment has 1,968 delivered orders, 74.34% compliance and 195.15 excess late orders against the overall late-rate benchmark. Hypothesis: product preparation or handling may take longer, particularly during busy periods; the dataset has no preparation-stage timestamps to verify this.
## B5 — Confidence Interval Evidence Check

For each segment and comparison group:

    gap = mean minutes (segment) − mean minutes (comparison)
    SE = sqrt(s1²/n1 + s2²/n2), using sample standard deviations
    95% CI = gap ± 1.96 × SE

Comparison	Segment n	Comparison n	Mean gap (minutes)	95% CI	Includes zero?
Evening vs all other day-parts	7387	12385	2.08	2.00 to 2.15	No
Whitefield vs other Bengaluru clusters	2478	7347	1.59	1.47 to 1.70	No
Mumbai Fruits & Vegetables vs other Mumbai categories	1968	7979	1.33	1.20 to 1.45	No
Ice Cream & Frozen vs Grocery & Staples, all hours	2387	5429	0.23	0.10 to 0.36	No
Ice Cream & Frozen vs Grocery & Staples, outside Evening	1201	3441	-0.11	-0.25 to 0.02	Yes

The first three bottleneck comparisons have intervals that exclude zero, indicating a difference in mean delivery time under this method's assumptions. Ice Cream & Frozen differs from Grocery & Staples over all hours, but the outside-Evening interval includes zero. This suggests its apparent overall weakness is closely associated with Evening performance rather than a clear difference outside Evening.
## C1 — Five Dashboard Worksheets

The Tableau dashboard is specified in dashboard_spec.md; it is a text specification, not an implemented interactive dashboard.
Worksheet	Question answered	Chart type	Columns shelf	Rows shelf	Marks / colour	Filters	Values shown
1. SLA KPI	Are we meeting the promise?	KPI text / big number	—	—	Compliance value; target reference	City	Overall 84.26%; target 90%; 19,772 delivered; 16,659 on time; 3,113 late
2. Weekly trend	Is performance improving or declining?	Line chart	Study week	Compliance %	Line; highlight target	City	Week 1 86.51%, Week 2 85.52%, Week 3 83.73%, Week 4 81.26%
3. Day-part	Which time period misses the promise?	Bar chart	Day-part	Compliance %	Bar; highlight Evening	City	Morning 92.19%, Midday 92.62%, Afternoon 92.83%, Evening 70.26%, Night 92.89%
4. Cluster	Which clusters have the greatest risk?	Horizontal bar chart	Cluster	Excess late orders	Green at/above 90% compliance; red below 90%	City; Top-N	Bengaluru Whitefield: 242.85 excess late orders, 74.46% compliance; all eight clusters available
5. Category	Which product categories underperform?	Bar chart	Category	Compliance %	Bar; highlight categories below target	City; day-part	Fruits & Vegetables 80.07%, Ice Cream & Frozen 83.07%, Personal Care & Household 84.82%, Grocery & Staples 85.56%, Dairy & Bakery 85.95%, Snacks & Beverages 86.06%
## C2 — Dashboard Interactivity and Annotations

    City filter: a single City filter applies to all five worksheets.
    Top-N parameter: integer parameter; default value 5; minimum 3; maximum 8. It limits the cluster chart to the top N clusters by excess late orders.
    Mark annotation: “SLA target: 90%” at the 90% reference line.
    Point annotation: “Evening compliance: 70.26%” at the Evening mark.
    Area annotation: “Evening is the major delivery-risk period” across the 19:00–21:59 day-part.

## C3 — Dashboard Layout and Refresh
Placement order on a 1200 × 768 canvas

    Header with dashboard title and selected date range.
    City filter and Top-N control directly below the title.
    KPI cards across the top: delivered orders, on-time orders, late orders and SLA compliance.
    Weekly trend and day-part performance in the main middle row.
    Cluster and category diagnosis in the lower row.
    Short notes / limitations at the bottom.

This order puts the overall status first, then shows when performance changes and where the operational risk is concentrated.

Refresh recommendation: Daily refresh using the latest completed delivery data. Real-time refresh is not recommended because this dashboard supports operational diagnosis rather than live order tracking; daily refresh avoids unnecessary processing cost while keeping performance information current.
## D1 — First-Read AI Prompt

Task: Analyse orders_raw.csv and identify data quality issues and headline delivery performance.

Context: The file contains order-level records with columns order_id (text), customer_id (text), store_id (text), city (text), order_ts (timestamp), category (text), items (integer), order_value_inr (numeric), distance_km (numeric), delivery_minutes (numeric or blank) and status (text: delivered or cancelled). The period is 2–29 November 2026. An order is on time when delivery_minutes <= 10; calculate SLA only on delivered orders.

Constraints: Use only these columns; compute all figures with code; list assumptions rather than guessing; state when a number cannot be computed.

Format: Report rows and columns, date range, column profile, quality issues, three headline numbers with the code used, and questions for the data owner.
## D2 — Audit of the Unverified AI Draft

Each of the eight supplied claims was checked against the dataset and executed SQL/Pandas outputs.
#	Quoted claim	Correct statement / figure	Proof query or pandas check	Error type
1	“The file holds 20,702 orders from 2 to 29 November 2026.”	20,702 is the raw row count. After removing 240 exact duplicates and 30 test rows, the cleaned dataset has 20,432 rows.	A1 reconciliation: raw 20,702; duplicates 240; test records 30; clean 20,432.	Raw/cleaned data confusion
2	“Mumbai delivered 3,380 orders.”	Mumbai delivered 9,947 orders.	A3 city SQL result: Mumbai delivered_orders = 9947.	Incorrect numerical figure
3	“Average customer satisfaction is 4.2/5 across all clusters.”	Satisfaction cannot be calculated; there is no satisfaction or rating column.	Inspect orders_clean.columns; no satisfaction/rating field exists.	Unsupported / fabricated metric
4	“The average delivery takes 7.7 minutes, so the 10-minute promise is met for almost every order.”	Mean delivery time is 7.68 minutes, but compliance is 84.26%; 3,113 delivered orders were late.	delivery_minutes.mean() on delivered rows; compare with delivery_minutes <= 10 compliance.	Misleading interpretation of an average
5	“The fastest delivery took 1.0 minute, a new record.”	The verified fastest delivery was 2.6 minutes.	orders_clean.loc[orders_clean.status == 'delivered', 'delivery_minutes'].min().	Incorrect numerical figure
6	“Compliance fell from 86.5% in week 1 to 81.3% in week 4, a 12-point drop.”	It fell from 86.51% to 81.26%, a decline of 5.25 percentage points.	A3 weekly SQL output; 86.51 - 81.26 = 5.25.	Arithmetic / percentage-point error
7	“Late deliveries are caused by a shortage of riders.”	Cause unknown. The dataset has no rider availability or staffing columns.	Inspect available columns; no rider or staffing field exists.	Unsupported causal claim
8	“Delays are skyrocketing everywhere, so the worst cluster should be closed.”	Risk is not uniform: Evening compliance is 70.26%; Whitefield late rate is 25.54%. The data supports investigation, not closure.	B1 day-part results and B2 cluster results.	Overgeneralisation and unsupported recommendation
## D3 — Reusable Pipeline

pipeline.py contains the required reusable functions:

    clean(raw, stores)
    check(raw, clean)
    summarize(clean)

It reads the raw data and store mapping, cleans the data, prints reconciliation, then prints overall and city-wise SLA compliance and the worst cluster.
Reproduction commands
python make_data.py
python clean.py
python pipeline.py
Verified pipeline output
## D3 — RECONCILIATION CHECK
Raw rows: 20702
Cleaned rows: 20432
Rows removed: 270
Missing city: 0
Missing cluster: 0

OVERALL SLA COMPLIANCE
Delivered orders: 19772
On-time orders: 16659
Compliance: 84.26 %

CITY-WISE COMPLIANCE
Bengaluru: 9825 delivered, 84.92%
Mumbai: 9947 delivered, 83.60%

WORST CLUSTER
Bengaluru Whitefield: 2478 delivered, 74.46% compliance
## E1 — Decision Memo
Decision Required

Approve a focused investigation of Evening delivery performance, with Bengaluru's Whitefield cluster as the first cluster-level priority. Overall SLA compliance is below the 90% target.
What We Found

Across 19,772 delivered orders, 16,659 were on time and 3,113 were late. Overall compliance was 84.26%, 5.74 percentage points below the 90% target. Bengaluru achieved 84.92%, compared with Mumbai at 83.60%; neither city met the target.

Evening compliance was 70.26%, while every other day-part exceeded 92%. Whitefield had 74.46% compliance and 633 late orders. Mumbai Fruits & Vegetables had 74.34% compliance.
Evidence
Pattern	Delivered	Compliance	Excess late orders
Evening	7,387	70.26%	1,033.95
Bengaluru — Whitefield	2,478	74.46%	242.85
Mumbai — Fruits & Vegetables	1,968	74.34%	195.15

The excess-late benchmark is the network-wide late rate (3,113 / 19,772). Weekly compliance declined from 86.51% in week 1 to 81.26% in week 4, a 5.25 percentage-point decline.
Recommendation

    Investigate Evening delivery operations first. Owner: City Operations Heads. Due: within 7 days.
    Review order allocation and delivery processes in Whitefield. Owner: Bengaluru City Operations Head. Due: within 7 days.
    Monitor daily SLA by city, cluster and day-part. Owner: Data Team. Due: within 14 days.
    Evaluate operational improvement costs before approving additional resources. Owner: Regional Operations Director. Due: within 14 days.

Next Steps

Establish a baseline, review operational records, test improvement actions and compare subsequent performance against the 90% target.
Limitations

The apparent category weakness of Ice Cream & Frozen is less clear outside Evening: its outside-Evening comparison with Grocery & Staples has a confidence interval that includes zero. The data does not establish causes. Rider availability, staffing and preparation-stage details are unavailable; cause unknown.
## E2 — Manager Explainer

Our overall delivery SLA compliance is 84.26%. This means that out of every 100 delivered orders, approximately 84 reached customers within the promised 10-minute limit, while around 16 were late.

The average delivery time was 7.68 minutes, which may appear good. However, an average does not tell us how many individual orders crossed the 10-minute promise. Some deliveries may be much faster, while others may be late. SLA compliance is therefore a better measure of whether we are meeting the customer promise.

A 95% confidence interval gives a range of plausible values for the difference between two groups' average delivery times. If the interval does not include zero, the observed difference is statistically distinguishable from zero at the 5% level under the method's assumptions. If it includes zero, the data does not provide clear evidence of a difference.

These results identify where to investigate; they do not prove why delays happen.
## E3 — Extension: Weekly Evening Share and Compliance (X3)
Objective and method

This analysis tests whether the share of Evening deliveries and Evening SLA compliance changed over the four study weeks. Only delivered orders are included. Evening is defined as 19:00–21:59. Evening share is Evening delivered orders divided by all delivered orders in that week. Compliance is calculated separately inside and outside Evening.
Results
Week	Delivered orders	Evening orders	Evening share	Evening compliance	Outside-Evening compliance
44 (study week 1)	4,936	1,732	35.09%	75.81%	92.29%
45 (study week 2)	4,960	1,786	36.01%	72.17%	93.04%
46 (study week 3)	4,935	1,863	37.75%	69.03%	92.64%
47 (study week 4)	4,941	2,006	40.60%	64.91%	92.44%
Interpretation

Evening share increased from 35.09% to 40.60%, a rise of 5.51 percentage points. At the same time, Evening compliance fell from 75.81% to 64.91%, a decline of 10.90 percentage points. Outside-Evening compliance remained above 92% in every week.

Both a rising Evening share and falling Evening compliance occurred alongside the overall week 1 to week 4 decline. This is an association, not proof that higher Evening volume caused lower compliance. Investigate Evening operations, allocation and capacity planning, and monitor both measures weekly against the 90% target.
## E4 — AI Usage Log and Validation
Sources

The analysis used the supplied raw orders and dark-stores datasets. Python, pandas and SQLite were used for cleaning, analysis and verification.
AI Usage

ChatGPT was used to explain requirements, help draft and review Python/SQL code, debug errors, interpret outputs and prepare documentation.
Tool	Task	Prompt summary	What needed checking	Changes / validation
ChatGPT	Python cleaning	Help create cleaning code	Duplicate and test-row counts	Checked counts against dataset
ChatGPT	SQL analysis	Calculate SLA and segment performance	Query outputs	Executed queries in SQLite
ChatGPT	Pandas analysis	Category and confidence intervals	Calculation and interpretation	Recomputed and checked results
ChatGPT	Pipeline	Build reusable functions	Consistency with prior results	Ran pipeline and compared outputs
ChatGPT	Documentation	Draft findings and explanations	Unsupported claims and figures	Corrected using actual outputs
Manual Checks

Python and SQL were executed locally. Raw and cleaned counts, overall/city/weekly KPIs, cluster/category/day-part findings and confidence intervals were checked. SQL and pandas results were compared.
Changes Made

Incorrect figures, an unsupported customer-satisfaction metric and an unsupported rider-shortage explanation were rejected. The weekly decline was corrected to 5.25 percentage points. The fastest delivery was verified as 2.6 minutes.
Analysis Limits

AI suggestions were not treated as evidence. Reported findings were checked against the dataset and local outputs. The data does not establish the causes of delivery delays.
## E5 — Engineering and Documentation Quality
README and order

This README contains the written responses in assignment order, labelled A1 through E5. Supporting files remain in the repository for detailed documentation and reproducibility.
Repository structure
Quick-Commerce-Delivery-SLA/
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
└── sql/
    ├── a3_kpi.sql
    ├── b1_daypart.sql
    ├── b2_cluster.sql
    └── b4_excess_late.sql
Reproducibility

The required run order is:
python make_data.py
python clean.py
python pipeline.py

The scripts were run successfully in this order and generated the expected raw and cleaned datasets and pipeline summaries.
SQL files

Each SQL file begins with a comment naming the question it answers:

    a3_kpi.sql: overall, city-wise and weekly SLA compliance.
    b1_daypart.sql: SLA performance by day-part.
    b2_cluster.sql: cluster late-rate ranking within each city.
    b4_excess_late.sql: excess late orders across day-part, cluster and city-category segments.

## Final checks

The repository is public and the project is on branch main. Check that no passwords, API keys or private information are present and that the repository contains no unnecessary files.
Conclusion

Overall delivery SLA compliance is 84.26%, below the 90% target. Evening deliveries are the clearest operational risk, with Bengaluru Whitefield and Mumbai Fruits & Vegetables also requiring investigation. The analysis identifies where attention should be focused, but the available dataset does not establish root causes. Further operational investigation is required before corrective actions are selected.

