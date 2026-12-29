import os
import pandas as pd
import matplotlib.pyplot as plt

folder = r"C:\Users\Sonia joseph\Documents\HeavySuppliersWarehouseDatasets"

products = pd.read_csv(os.path.join(folder, "products.csv"))
orders = pd.read_csv(os.path.join(folder, "sales_orders_header.csv"))
items = pd.read_csv(os.path.join(folder, "sales_orders_lines.csv"))

delivered = orders[orders["order_status"] == "Delivered"]
df = items.merge(delivered, on="so_id").merge(
    products[["product_id", "product_name", "category", "unit_cost"]], on="product_id"
)

df["cogs"] = df["quantity"] * df["unit_cost"]
df["profit"] = df["line_total"] - df["cogs"]

prod_df = (
    df.groupby(["product_id", "product_name", "category"], as_index=False)
    .agg(units=("quantity", "sum"), revenue=("line_total", "sum"), profit=("profit", "sum"))
    .sort_values("revenue", ascending=False)
)
prod_df["margin"] = (prod_df["profit"] / prod_df["revenue"]) * 100

cat_df = (
    prod_df.groupby("category", as_index=False)
    .agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
    .sort_values("revenue", ascending=False)
)


fig, axes = plt.subplots(2, 2, figsize=(15, 11))
fig.suptitle("Product & Category Performance Dashboard", fontsize=16, fontweight="bold")

top_rev = prod_df.head(10).sort_values("revenue")
bars1 = axes[0, 0].barh(top_rev["product_name"], top_rev["revenue"] / 1e9, color="skyblue")
axes[0, 0].set_title("Top 10 Products by Net Revenue (INR Billions)")
axes[0, 0].set_xlabel("Net Revenue (INR Billions)")
axes[0, 0].set_xlim(0, top_rev["revenue"].max() / 1e9 * 1.22)
axes[0, 0].grid(axis="x", linestyle="--", alpha=0.5)

for b in bars1:
    w = b.get_width()
    axes[0, 0].text(w + 0.08, b.get_y() + b.get_height() / 2, f"INR {w:.2f}B", va="center", fontsize=9)

# 2. Top 10 Products by Gross Margin %
top_m = prod_df.sort_values("margin").tail(10)
bars2 = axes[0, 1].barh(top_m["product_name"], top_m["margin"], color="lightgreen")
axes[0, 1].set_title("Top 10 Products by Gross Margin (%)")
axes[0, 1].set_xlabel("Gross Margin (%)")
axes[0, 1].set_xlim(0, 52)
axes[0, 1].grid(axis="x", linestyle="--", alpha=0.5)

for b in bars2:
    w = b.get_width()
    axes[0, 1].text(w + 0.5, b.get_y() + b.get_height() / 2, f"{w:.1f}%", va="center", fontsize=9)

# 3. Top 8 Categories: Revenue vs Profit
top_cats = cat_df.head(8)
x = range(len(top_cats))
w = 0.38

axes[1, 0].bar([i - w / 2 for i in x], top_cats["revenue"] / 1e9, width=w, label="Net Revenue (INR B)", color="orange")
axes[1, 0].bar([i + w / 2 for i in x], top_cats["profit"] / 1e9, width=w, label="Gross Profit (INR B)", color="blue")
axes[1, 0].set_xticks(list(x))
axes[1, 0].set_xticklabels(top_cats["category"], rotation=30, ha="right")
axes[1, 0].set_title("Top 8 Categories: Revenue vs. Gross Profit")
axes[1, 0].set_ylabel("Amount (INR Billions)")
axes[1, 0].grid(axis="y", linestyle="--", alpha=0.5)
axes[1, 0].legend()

# 4. Revenue vs Margin Scatter Plot
axes[1, 1].scatter(prod_df["revenue"] / 1e9, prod_df["margin"], color="darkblue", s=80, alpha=0.85)
avg_m = prod_df["margin"].mean()
avg_r = prod_df["revenue"].mean() / 1e9

axes[1, 1].axhline(avg_m, color="red", linestyle="--", linewidth=1, label=f"Avg Margin ({avg_m:.1f}%)")
axes[1, 1].axvline(avg_r, color="gray", linestyle="--", linewidth=1, label=f"Avg Revenue (INR {avg_r:.2f}B)")

for _, row in prod_df.iterrows():
    if row["revenue"] > 1.5e9 or row["margin"] > 41:
        axes[1, 1].text(row["revenue"] / 1e9 + 0.05, row["margin"], row["product_id"], fontsize=8.5, fontweight="bold")

axes[1, 1].set_title("Portfolio Matrix: Revenue vs. Gross Margin %")
axes[1, 1].set_xlabel("Net Revenue (INR Billions)")
axes[1, 1].set_ylabel("Gross Margin (%)")
axes[1, 1].grid(True, linestyle="--", alpha=0.5)
axes[1, 1].legend(loc="upper right", fontsize=8.5)

plt.tight_layout(rect=[0, 0, 1, 0.95])

out_file = os.path.join(folder, "product_performance_dashboard.png")
plt.savefig(out_file, dpi=150)
print("Saved to:", out_file)

plt.show()
