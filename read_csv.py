import pandas as pd

df = pd.read_csv("students.csv")

print(df)
print()
print("Students:", len(df))
print("Average score:", df["score"].mean())
print()
print(df.groupby("city")["score"].mean())