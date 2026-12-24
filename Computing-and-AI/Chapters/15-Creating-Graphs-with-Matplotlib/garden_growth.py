import matplotlib.pyplot as plt

days = [1, 2, 3, 4, 5]
heights_cm = [4, 5, 7, 8, 11]
assert len(days) == len(heights_cm)
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(days, heights_cm, marker="o", label="Plant A")
ax.set(title="Garden growth (fictional example)", xlabel="Day", ylabel="Height (cm)")
ax.set_xticks(days)
ax.grid(alpha=0.3)
ax.legend()
fig.savefig("garden_growth.png", dpi=200, bbox_inches="tight")
fig.savefig("garden_growth.svg", bbox_inches="tight")
plt.show()
