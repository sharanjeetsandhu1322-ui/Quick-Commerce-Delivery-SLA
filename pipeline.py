
import pandas as pd
import sqlite3


def clean(raw, stores):
    # Remove exact duplicate rows
    data = raw.drop_duplicates().copy()

    # Remove test customers
    data = data[data["customer_id"] != "test_01"].copy()

    # Remove existing city and cluster columns before merging
    data = data.drop(columns=["city", "cluster"], errors="ignore")

    # Add city and cluster from store data
    data = data.merge(stores, on="store_id", how="left")

    return data


def check(raw, cleaned):
    print("\nD3 — RECONCILIATION CHECK")
    print("Raw rows:", len(raw))
    print("Cleaned rows:", len(cleaned))
    print("Rows removed:", len(raw) - len(cleaned))
    print("Missing city:", cleaned["city"].isna().sum())
    print("Missing cluster:", cleaned["cluster"].isna().sum())


def summarize(cleaned):
    delivered = cleaned[cleaned["status"] == "delivered"].copy()

    delivered["on_time"] = delivered["delivery_minutes"] <= 10

    print("\nOVERALL SLA COMPLIANCE")
    print("Delivered orders:", len(delivered))
    print("On-time orders:", delivered["on_time"].sum())
    print(
        "Compliance:",
        round(delivered["on_time"].mean() * 100, 2),
        "%"
    )

    print("\nCITY-WISE COMPLIANCE")
    city_summary = delivered.groupby("city").agg(
        delivered_orders=("order_id", "count"),
        on_time_orders=("on_time", "sum")
    )

    city_summary["compliance_pct"] = (
        city_summary["on_time_orders"]
        / city_summary["delivered_orders"] * 100
    ).round(2)

    print(city_summary)

    print("\nWORST CLUSTER")
    cluster_summary = delivered.groupby(
        ["city", "cluster"]
    ).agg(
        delivered_orders=("order_id", "count"),
        on_time_orders=("on_time", "sum")
    )

    cluster_summary["compliance_pct"] = (
        cluster_summary["on_time_orders"]
        / cluster_summary["delivered_orders"] * 100
    ).round(2)

    print(cluster_summary.sort_values("compliance_pct").head(1))


if __name__ == "__main__":
    raw = pd.read_csv("orders_raw.csv")
    stores = pd.read_csv("dark_stores.csv")

    cleaned = clean(raw, stores)
    check(raw, cleaned)
    cleaned.to_csv("orders_clean.csv", index=False)

    summarize(cleaned)
