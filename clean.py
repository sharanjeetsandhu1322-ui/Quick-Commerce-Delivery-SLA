import pandas as pd
raw = pd.read_csv("orders_raw.csv")
stores = pd.read_csv("dark_stores.csv")

print("RAW DATA SHAPE:", raw.shape)
print("STORE DATA SHAPE:", stores.shape)

import pandas as pd
# Load both CSV files
raw = pd.read_csv("orders_raw.csv")
stores = pd.read_csv("dark_stores.csv")

# Check original data
print("RAW DATA SHAPE:", raw.shape)
print("STORE DATA SHAPE:", stores.shape)

# Count exact duplicates rows
duplicate_count = raw.duplicated().sum()

print("EXACT DUPLICATE ROWS:", duplicate_count)
# Remove exact duplcate rows
cleaned = raw.drop_duplicates().copy()

print("ROWS AFTER DUPLICATE REMOVAL:", len(cleaned))

# Count test records
test_count = (cleaned['customer_id'] == "test_01").sum()

# Remove test records
cleaned = cleaned[cleaned["customer_id"] != "test_01"].copy()

print("TEST RECORDS REMOVED;", test_count)
print("ROWS AFTER TEST REMOVAL:", len(cleaned))

# Prepare store information
store_info = stores[["store_id", "city", "cluster"]].copy()

# Remove original city before replacing it
cleaned = cleaned.drop(columns=["city"])

# Merge correct city and cluster using store_id
cleaned = cleaned.merge(
    store_info,
    on="store_id",
    how="left",
    validate="many_to_one"

)
print("ROWS AFTER SOME STORE MERGE:", len(cleaned))
print("MISSING CITY:", cleaned["city"].isna().sum())
print("MISSING CLUSTER:", cleaned["cluster"].isna().sum())
print("UNIQUE STORES:", cleaned["store_id"].nunique())

# Save cleaned dataset
cleaned.to_csv("orders_clean.csv", index=False)

print('CLEANED FILE SAVED: orders_clean.csv')
print("FINAL CLEANED ROWS:", len(cleaned))
