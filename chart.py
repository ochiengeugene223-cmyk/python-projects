import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("students.csv")

plt.figure(figsize=(8, 5))
plt.bar(df["name"], df["score"], color="#1a4d8f")
plt.title("Student Scores")
plt.xlabel("Student")
plt.ylabel("Score")
plt.savefig("scores.png")
plt.show()