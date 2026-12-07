import pandas as pd

data = {
    "name": ["Amina", "Juma", "Wanjiru", "Otieno"],
    "score": [82, 67, 91, 74],
    "city": ["Nairobi", "Mombasa", "Nairobi", "Kisumu"],
}

df = pd.DataFrame(data)
print(df)
print()
print(df["score"].mean())
print(df["score"].max())
print(df[df["score"] > 80])
print()
print(df[df["city"] == "Nairobi"])
print()
print(df.sort_values("score", ascending=False))
print()
print(df.groupby("city")["score"].sum())
print()
print(df["city"].value_counts())