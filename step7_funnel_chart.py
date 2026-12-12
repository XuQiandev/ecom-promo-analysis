# step7_funnel_chart.py —— 大促 vs 平日 漏斗对比图
# 数字来源：step5 / step6 的运行结果
import os
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

os.makedirs("output/figures", exist_ok=True)

# 四组数据：大促新客 / 大促老客 / 平日新客 / 平日老客
labels = ["大促-新客", "大促-老客", "平日-新客", "平日-老客"]
cart_rate = [32.09, 42.01, 11.98, 17.79]   # 浏览 → 加购
buy_rate  = [42.85, 36.45, 52.89, 55.63]   # 加购 → 购买

colors = ["#C0504D", "#C0504D", "#4F81BD", "#4F81BD"]   # 红=大促，蓝=平日

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# 左图：浏览→加购
axes[0].bar(labels, cart_rate, color=colors)
axes[0].set_title("浏览 → 加购 转化率")
axes[0].set_ylabel("转化率 (%)")
for i, v in enumerate(cart_rate):
    axes[0].text(i, v + 0.8, f"{v:.1f}%", ha="center", fontsize=9)

# 右图：加购→购买
axes[1].bar(labels, buy_rate, color=colors)
axes[1].set_title("加购 → 购买 转化率")
axes[1].set_ylabel("转化率 (%)")
for i, v in enumerate(buy_rate):
    axes[1].text(i, v + 0.8, f"{v:.1f}%", ha="center", fontsize=9)

for ax in axes:
    ax.set_ylim(0, 65)
    ax.grid(axis="y", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.suptitle("大促让「加购」翻倍，却让「成交」变难", fontsize=14)
plt.tight_layout()
plt.savefig("output/figures/fig2_funnel_compare.png", dpi=150)
plt.show()

print("图已保存到 output/figures/fig2_funnel_compare.png")