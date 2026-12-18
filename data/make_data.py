import numpy as np, pandas as pd
rng = np.random.default_rng(42)
N, today = 300, pd.Timestamp("2026-12-15")
cats = ["Electronics","Fashion","Groceries","Home & Kitchen","Beauty","Books","Sports"]
# (share, recency days range, orders range, avg order value range)
arche = [(.18,(1,30),(12,30),(900,2500)),(.27,(10,90),(5,12),(500,1500)),
         (.30,(120,250),(4,10),(400,1400)),(.25,(200,365),(1,3),(200,900))]
rows=[]
for i in range(N):
    a = arche[rng.choice(4,p=[x[0] for x in arche])]
    o = int(rng.integers(*a[2])); r = int(rng.integers(*a[1]))
    rows.append(dict(customer_id=f"C{i+1:04d}", city_tier=int(rng.choice([1,2,3],p=[.4,.35,.25])),
        last_purchase_date=(today-pd.Timedelta(days=r)).date(), orders_12m=o,
        spend_12m=round(o*rng.uniform(*a[3]),2), top_category=rng.choice(cats)))
df = pd.DataFrame(rows)
z = df.sample(4, random_state=1).index          # edge case: zero-order customers
df.loc[z,["orders_12m","spend_12m","last_purchase_date"]] = [0,0.0,None]
df.to_csv("customer_purchases.csv", index=False)
print(df.shape); print(df.head(3))
