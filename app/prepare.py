"""Build the small file the dashboard reads. Run from the repo root: python app/prepare.py"""
import pandas as pd

o = pd.read_csv("data/orders_clean.csv", parse_dates=["created_ist"])
rider = pd.read_csv("data/cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
users = pd.read_csv("data/experiment_assignment.csv").set_index("customer_id").experiment_group

o["hour"] = o.created_ist.dt.hour
o["week"] = (o.created_ist - pd.Timestamp("2026-08-03")).dt.days // 7 + 1
o["group"] = o.customer_id.map(users).fillna("not assigned")
o["customer"] = pd.factorize(o.customer_id)[0]  # no need to publish real ids
o["commission"] = 0.22 * (o.gmv - o.discount)
o["fee"] = o.delivery_fee
o["rider"] = o.hour.map(rider)
o["margin"] = o.commission + o.fee - o.rider - 7  # 7 = packaging

# a night store costs 2300 a night, so split each week's cost over that store's night orders
night = o.is_night & o.since_launch
per_week = o[night].groupby(["store_id", "week"]).order_id.transform("count")
o["store_cost"] = 0.0
o.loc[night, "store_cost"] = 7 * 2300 / per_week
o["margin"] -= o.store_cost
o["on_time"] = o.delivered_minutes <= o.promised_minutes

cols = ["city", "store_id", "week", "hour", "group", "customer", "gmv", "refund", "commission", "fee", "rider", "margin", "store_cost", "on_time"]
o[cols].to_parquet("app/orders.parquet", index=False)

check = o[night].margin.mean()
print(f"night margin per order: {check:.2f}")
