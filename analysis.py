
import pandas as pd
import sqlite3

df = pd.read_csv("orders_clean.csv")

conn = sqlite3.connect(":memory:")
df.to_sql("orders", conn, index=False, if_exists="replace")

sql_files = [
    "sql/a3_kpi.sql",
    "sql/b1_daypart.sql",
    "sql/b2_cluster.sql",
    "sql/b4_excess_late.sql"
]

for filename in sql_files:

    with open(filename, "r") as file:
        queries = file.read().split(";")

    for i, query in enumerate(queries, start=1):

        if query.strip():

            result = pd.read_sql_query(query, conn)

            print("\n", filename, "— QUERY", i)
            print(result.to_string(index=False))

# B3 — Category-wise SLA Analysis

delivered = df[df["status"] == "delivered"].copy()

delivered["on_time"] = delivered["delivery_minutes"] <= 10

# Overall category compliance
category_summary = delivered.groupby("category").agg(
    delivered_orders=("order_id", "count"),
    on_time_orders=("on_time", "sum")
)

category_summary["compliance_pct"] = (
    category_summary["on_time_orders"]
    / category_summary["delivered_orders"] * 100
).round(2)

category_summary = category_summary.sort_values("compliance_pct")

print("\nB3 — CATEGORY-WISE SLA")
print(category_summary.to_string())

# Identify two weakest categories
weakest_two = category_summary.head(2).index

print("\nTWO WEAKEST CATEGORIES:")
print(list(weakest_two))

# Test weakest categories by city and day-part
delivered["hour"] = pd.to_datetime(delivered["order_ts"]).dt.hour

delivered["time_group"] = delivered["hour"].apply(
    lambda hour: "Evening" if 19 <= hour <= 21 else "Other Hours"
)

weakest_analysis = delivered[
    delivered["category"].isin(weakest_two)
].groupby(["category", "city", "time_group"]).agg(
    delivered_orders=("order_id", "count"),
    on_time_orders=("on_time", "sum")
)

weakest_analysis["compliance_pct"] = (
    weakest_analysis["on_time_orders"]
    / weakest_analysis["delivered_orders"] * 100
).round(2)

print("\nWEAKEST CATEGORIES — CITY AND EVENING TEST")
print(weakest_analysis.to_string())
# B5 — 95% Confidence Interval Analysis

import numpy as np

def confidence_interval(group1, group2):

    n1 = len(group1)
    n2 = len(group2)

    mean1 = group1.mean()
    mean2 = group2.mean()

    s1 = group1.std(ddof=1)
    s2 = group2.std(ddof=1)

    gap = mean1 - mean2

    se = np.sqrt((s1**2 / n1) + (s2**2 / n2))

    lower = gap - 1.96 * se
    upper = gap + 1.96 * se

    return round(gap, 2), round(lower, 2), round(upper, 2)


print("\nB5 — CONFIDENCE INTERVAL FUNCTION READY")
# Prepare delivered orders for B5

delivered["delivery_minutes"] = pd.to_numeric(
    delivered["delivery_minutes"]
)

delivered["hour"] = pd.to_datetime(
    delivered["order_ts"]
).dt.hour

delivered["day_part"] = delivered["hour"].apply(
    lambda h:
        "Morning" if 7 <= h <= 10 else
        "Midday" if 11 <= h <= 14 else
        "Afternoon" if 15 <= h <= 18 else
        "Evening" if 19 <= h <= 21 else
        "Night" if 22 <= h <= 23 else
        "Other"
)

print("\nB5 — DATA PREPARATION COMPLETE")
print("Delivered records:", len(delivered))
# B5 — 95% Confidence Interval Comparisons

def run_comparison(name, group1, group2):

    gap, lower, upper = confidence_interval(
        group1["delivery_minutes"],
        group2["delivery_minutes"]
    )

    includes_zero = lower <= 0 <= upper

    print("\n", name)
    print("Group 1 Orders:", len(group1))
    print("Group 2 Orders:", len(group2))
    print("Mean Gap:", gap)
    print("95% CI:", lower, "to", upper)
    print("Includes Zero:", includes_zero)


# 1. Evening vs all other day-parts

evening = delivered[delivered["day_part"] == "Evening"]
other_dayparts = delivered[
    ~delivered["day_part"].isin(["Evening", "Other"])
]

run_comparison(
    "EVENING vs OTHER DAY-PARTS",
    evening,
    other_dayparts
)


# 2. Bengaluru Whitefield vs other Bengaluru clusters

whitefield = delivered[
    (delivered["city"] == "Bengaluru") &
    (delivered["cluster"] == "Whitefield")
]

other_bengaluru = delivered[
    (delivered["city"] == "Bengaluru") &
    (delivered["cluster"] != "Whitefield")
]

run_comparison(
    "BENGALURU WHITEFIELD vs OTHER BENGALURU CLUSTERS",
    whitefield,
    other_bengaluru
)


# 3. Mumbai Fruits & Vegetables vs other Mumbai categories

mumbai_fv = delivered[
    (delivered["city"] == "Mumbai") &
    (delivered["category"] == "Fruits & Vegetables")
]

other_mumbai_categories = delivered[
    (delivered["city"] == "Mumbai") &
    (delivered["category"] != "Fruits & Vegetables")
]

run_comparison(
    "MUMBAI FRUITS & VEGETABLES vs OTHER CATEGORIES",
    mumbai_fv,
    other_mumbai_categories
)


# 4. Ice Cream & Frozen vs Grocery & Staples — all hours

icecream = delivered[
    delivered["category"] == "Ice Cream & Frozen"
]

grocery = delivered[
    delivered["category"] == "Grocery & Staples"
]

run_comparison(
    "ICE CREAM vs GROCERY — ALL HOURS",
    icecream,
    grocery
)


# 5. Ice Cream & Frozen vs Grocery & Staples — outside Evening

icecream_outside = icecream[
    icecream["day_part"] != "Evening"
]

grocery_outside = grocery[
    grocery["day_part"] != "Evening"
]

run_comparison(
    "ICE CREAM vs GROCERY — OUTSIDE EVENING",
    icecream_outside,
    grocery_outside
)
# D2 — AI Draft Audit: Data Verification

print("\nD2 — AI CLAIM VERIFICATION")

# 1. Total orders
print("\n1. TOTAL ORDERS:", len(df))

# 2. Mumbai delivered orders
print("\n2. MUMBAI DELIVERED ORDERS:",
      len(delivered[delivered["city"] == "Mumbai"]))

# 3. Customer satisfaction column check
print("\n3. AVAILABLE COLUMNS:")
print(df.columns.tolist())

# 4. Average delivery time
print("\n4. AVERAGE DELIVERY MINUTES:",
      round(delivered["delivery_minutes"].mean(), 2))

# 5. Fastest delivery
print("\n5. FASTEST DELIVERY:",
      delivered["delivery_minutes"].min())

# 6. Weekly compliance
print("\n6. WEEKLY COMPLIANCE:")
print(pd.read_sql_query(
    "SELECT STRFTIME('%W', order_ts) AS week_number, "
    "ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) "
    "/ COUNT(*), 2) AS compliance_pct "
    "FROM orders WHERE status = 'delivered' "
    "GROUP BY week_number ORDER BY week_number",
    conn
).to_string(index=False))

# 7. Late delivery cause check
print("\n7. AVAILABLE CAUSE-RELATED COLUMNS:")
print(df.columns.tolist())

# 8. Cluster performance
print("\n8. CLUSTER PERFORMANCE:")
print(pd.read_sql_query(
    "SELECT city, cluster, COUNT(*) AS delivered_orders, "
    "SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders "
    "FROM orders WHERE status = 'delivered' "
    "GROUP BY city, cluster ORDER BY late_orders DESC",
    conn
).to_string(index=False))

conn.close()


# E3 — Weekly Evening Share and Compliance

import pandas as pd

e3_data = pd.read_csv("orders_clean.csv")

# Keep delivered orders only
e3_data = e3_data[
    e3_data["status"] == "delivered"
].copy()

# Extract hour and week
e3_data["order_ts"] = pd.to_datetime(e3_data["order_ts"])
e3_data["hour"] = e3_data["order_ts"].dt.hour
e3_data["week_number"] = (
    e3_data["order_ts"].dt.strftime("%W").astype(int)
)

# Define Evening: 19:00 to 21:59
e3_data["evening"] = e3_data["hour"].between(19, 21)

# On-time delivery: 10 minutes or less
e3_data["on_time"] = e3_data["delivery_minutes"] <= 10

# Weekly analysis
e3_results = []

for week, group in e3_data.groupby("week_number"):

    evening_orders = group[group["evening"]]
    outside_orders = group[~group["evening"]]

    e3_results.append({
        "week_number": week,
        "delivered_orders": len(group),
        "evening_orders": len(evening_orders),
        "evening_share_pct": round(
            len(evening_orders) / len(group) * 100, 2
        ),
        "evening_compliance_pct": round(
            evening_orders["on_time"].mean() * 100, 2
        ),
        "outside_evening_compliance_pct": round(
            outside_orders["on_time"].mean() * 100, 2
        )
    })

e3_table = pd.DataFrame(e3_results)

print("\nE3 — WEEKLY EVENING ANALYSIS")
print(e3_table.to_string(index=False))
