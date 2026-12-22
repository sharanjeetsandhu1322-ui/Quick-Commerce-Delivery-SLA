# D1 — AI Analysis Prompt

**Task:** Analyse the Quick-Commerce Delivery SLA dataset and identify the major operational factors associated with late deliveries.

**Context:** The dataset contains order-level records from 2–29 November 2026 across Bengaluru and Mumbai. Important columns include order_id, city, cluster, category, order_ts, delivery_minutes and status. Only delivered orders are used for SLA calculations. An order is on time when delivery_minutes is less than or equal to 10.

**Constraints:**
- Use only the provided dataset and verified calculations.
- Do not assume causes without supporting evidence.
- Compare cities, clusters, categories, weeks and day-parts.
- Calculate SLA compliance using on-time delivered orders divided by all delivered orders.
- Distinguish correlation from causation.

**Format:** Present key findings with supporting figures, identify the largest excess-late segments, explain important comparisons and confidence intervals, and provide practical operational recommendations. Clearly state limitations and unknown causes.