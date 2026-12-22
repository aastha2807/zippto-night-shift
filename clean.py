"""Cleaning for Zippto Night Owl. Run from the repo root: python clean.py
Reads data/orders.csv, writes data/orders_clean.csv (one row per delivered order)."""
import pandas as pd

raw = pd.read_csv("data/orders.csv")
print("raw rows:", len(raw))

# legacy_pos stamps end in Z (UTC), app stamps are already IST
utc = raw.created_at.str.endswith("Z")
print("UTC rows:", utc.sum())
times = pd.to_datetime(raw.created_at.str.rstrip("Z"), format="mixed")
raw["created_ist"] = times.where(~utc, times + pd.Timedelta("5h30min"))

city_names = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}
raw["city"] = raw.city.str.strip().str.lower().map(city_names)
assert raw.city.notna().all(), "there is a city spelling I haven't mapped"

# the same order can come from both systems, so match on order_id, not the whole row
clash = raw.groupby("order_id")[["created_ist", "gmv", "status"]].nunique().gt(1).sum()
print("duplicates that disagree:", clash.to_dict())
orders = raw.drop_duplicates("order_id")
print("duplicate rows removed:", len(raw) - len(orders))

before = len(orders)
orders = orders[~orders.is_test]
print("test orders removed:", before - len(orders))

# refunds are their own rows (O123-R). Attach them to the original order.
is_refund = orders.status == "REFUNDED"
refunds = orders[is_refund]
refund_by_order = -refunds.set_index(refunds.order_id.str.removesuffix("-R")).gmv

done = orders[orders.status == "DELIVERED"].copy()
done["refund"] = done.order_id.map(refund_by_order).fillna(0)
print("refunds with no delivered order:", (~refund_by_order.index.isin(done.order_id)).sum())

done["is_night"] = done.created_ist.dt.hour < 4
done["since_launch"] = done.created_ist >= "2026-09-28"

done.to_csv("data/orders_clean.csv", index=False)
print("delivered orders:", len(done))
