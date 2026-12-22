\# Quick-Commerce Delivery SLA Dashboard Specification



\## Dashboard Purpose

The dashboard will help operations teams identify delivery SLA gaps across cities, clusters, categories and day-parts.



\## KPI Definitions

\- Total Delivered Orders: Count of orders with delivered status.

\- On-Time Orders: Delivered orders completed within 10 minutes.

\- Late Orders: Delivered orders taking more than 10 minutes.

\- SLA Compliance: On-time orders divided by total delivered orders × 100.

\- SLA Target: 90% in every city.



\## Dashboard Filters

\- City: Apply to all worksheets.

\- Top-N: Integer parameter, default value 5, minimum 3 and maximum 8.

\- Cluster chart: Rank clusters using excess late orders.



\## Five Worksheets



\### 1. Overall SLA Performance

Show total delivered orders, on-time orders, late orders and overall SLA compliance.



\### 2. City-wise SLA Comparison

Compare Bengaluru and Mumbai compliance against the 90% target.



\### 3. Weekly SLA Trend

Show weekly SLA compliance for all four weeks and highlight the trend.



\### 4. Day-part Performance

Compare Morning, Midday, Afternoon, Evening and Night compliance.



\### 5. Cluster and Category Diagnosis

Show clusters ranked by excess late orders and category-wise SLA performance. Include Top-N selection.



\## Required Dashboard Annotations



1\. Mark annotation:

&#x20;  Highlight the 90% SLA target.



2\. Point annotation:

&#x20;  Highlight Evening compliance of 70.26%.



3\. Area annotation:

&#x20;  Highlight the Evening period as the major delivery-risk area.



\## Dashboard Layout

\- Canvas size: 1200 × 768 pixels.

\- Keep KPI cards at the top.

\- Place filters in a consistent position.

\- Use clear titles and readable labels.

\- Maintain consistent formatting across worksheets.



\## Refresh Recommendation

Refresh the dashboard daily using the latest completed delivery data.



Real-time refresh is not recommended because the analysis is designed for operational diagnosis rather than live order tracking. Daily refresh reduces unnecessary processing costs while keeping performance information current.N

