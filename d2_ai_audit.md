# D2 — AI Draft Audit

## Claim 1: Total Orders

**AI Claim:** "File holds 20,702 orders from 2 to 29 Nov 2026."

**Correct Finding:** The raw dataset contains 20,702 rows. After removing 240 exact duplicates and 30 test records, the cleaned dataset contains 20,432 rows.

**Proof:** A1 cleaning output — raw rows: 20,702; final cleaned rows: 20,432.

**Error Type:** Raw and cleaned data confusion.

## Claim 2: Mumbai Delivered Orders

**AI Claim:** "Mumbai delivered 3,380 orders."

**Correct Finding:** Mumbai had 9,947 delivered orders.

**Proof:** A3 SQL city-wise KPI output.

**Error Type:** Incorrect numerical figure.

## Claim 3: Customer Satisfaction

**AI Claim:** "Average customer satisfaction is 4.2/5 across all clusters."

**Correct Finding:** Customer satisfaction cannot be calculated because the dataset has no customer satisfaction or rating column.

**Proof:** Pandas output listing all available columns.

**Error Type:** Unsupported/fabricated metric.

## Claim 4: Average Delivery Time

**AI Claim:** "Average delivery is 7.7 minutes, so the promise was met for almost every order."

**Correct Finding:** Average delivery time is 7.68 minutes, but SLA compliance is only 84.26%, below the 90% target. There were 3,113 late delivered