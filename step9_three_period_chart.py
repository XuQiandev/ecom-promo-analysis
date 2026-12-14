# step9_three_period_chart.py —— 四段对比（3 个率 + 1 个量）
import os
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

os.makedirs("output/figures", exist_ok=True)

periods   = ["大促前", "预热", "大促", "大促后"]
cart_rate = [11.21, 20.67, 37.31, 14.61]
buy_rate  = [71.35, 24.55, 39.05, 54.40]
overall   = [8.00,  5.08,  14.57, 7.95]
buy_users = [9434, 11993, 39009, 9583]      # 日均购买用户

colors = ["#8C8C8C", "#E89923", "#C0504D", "#4F81BD"]

panels = [
    ("浏览 → 加购",  cart_rate, 45,    "{:.1f}%"),
    ("加购 → 购买",  buy_rate,  80,    "{:.1f}%"),
    ("整体转化",     overall,   18,    "{:.1f}%"),
    ("日均购买用户", buy_users, 45000, "{:,.0f}"),
]

fig, axes = plt.subplots(1, 4, figsize=(19, 4.5))

for ax, (title, vals, ymax, fmt) in zip(axes, panels):
    ax.bar(periods, vals, color=colors)
    ax.axhline(vals[0], linestyle="--", color="#666666", linewidth=1)
    ax.set_title(title)
    ax.set_ylim(0, ymax)
    for i, v in enumerate(vals):
        ax.text(i, v + ymax * 0.02, fmt.format(v), ha="center", fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)

fig.suptitle("成交率未回到大促前，但日均购买量持平：未见需求透支", fontsize=14)
plt.tight_layout()
plt.savefig("output/figures/fig3_three_period.png", dpi=150)
plt.show()

print("图已保存到 output/figures/fig3_three_period.png")