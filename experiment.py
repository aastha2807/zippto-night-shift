"""Free delivery vs control. Run from the repo root: python experiment.py"""
import numpy as np
import pandas as pd
from scipy import stats

orders = pd.read_csv("data/orders_clean.csv", parse_dates=["created_ist"])
users = pd.read_csv("data/experiment_assignment.csv")
rider = pd.read_csv("data/cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order

# margin before night store cost (that cost is fixed, whichever group orders)
orders["margin"] = (0.22 * (orders.gmv - orders.discount) + orders.delivery_fee
                    - orders.created_ist.dt.hour.map(rider) - 7)


def per_user(df, col, how):
    """One value per assigned user, 0 for those with no orders."""
    return users.customer_id.map(df.groupby("customer_id")[col].agg(how)).fillna(0)


def compare(name, values):
    free = values[users.experiment_group == "free_delivery"].dropna()
    ctrl = values[users.experiment_group == "control"].dropna()
    diff = free.mean() - ctrl.mean()
    se = np.sqrt(free.var() / len(free) + ctrl.var() / len(ctrl))
    p = stats.ttest_ind(free, ctrl, equal_var=False).pvalue
    print(f"{name:28} free {free.mean():9.4f}  control {ctrl.mean():9.4f}  "
          f"diff {diff:8.4f}  95% CI [{diff - 1.96 * se:.4f}, {diff + 1.96 * se:.4f}]  p={p:.4g}")


before = orders[~orders.since_launch]
after = orders[orders.since_launch]
night = after[after.is_night]

sizes = users.experiment_group.value_counts()
print(sizes.to_string())
print("split check p =", round(stats.chisquare(sizes).pvalue, 4))

print("\nBefore launch (groups should look the same)")
compare("orders per user", per_user(before, "order_id", "count"))
compare("spend per user", per_user(before, "gmv", "sum"))

print("\nSince launch")
compare("night conversion", (per_user(night, "order_id", "count") > 0).astype(float))
compare("night orders per user", per_user(night, "order_id", "count"))
# order value only exists for users who ordered, so no zero fill here
compare("night AOV (buyers only)", users.customer_id.map(night.groupby("customer_id").gmv.mean()))
compare("night margin per user", per_user(night, "margin", "sum"))
compare("all-day margin per user", per_user(after, "margin", "sum"))

print("\nLift in night orders by week")
group = night.customer_id.map(users.set_index("customer_id").experiment_group)
week = (night.created_ist - pd.Timestamp("2026-09-28")).dt.days // 7 + 1
weekly = pd.crosstab(week.rename("week"), group) / sizes
weekly["lift_pct"] = 100 * (weekly.free_delivery / weekly.control - 1)
print(weekly.round(4).to_string())

print("\nCity mix by group (another balance check)")
city = users.merge(pd.read_csv("data/customers.csv"), on="customer_id")
mix = pd.crosstab(city.city, city.experiment_group)
print((mix / mix.sum()).round(4).to_string())
print("chi-square p =", round(stats.chi2_contingency(mix).pvalue, 4))
