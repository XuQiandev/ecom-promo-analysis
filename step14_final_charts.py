# step14_final_charts.py —— 最终图表（原版数据 + 修正口径）
import os
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

os.makedirs("output/figures", exist_ok=True)

periods   = ["早期\n11/1–7", "基线\n11/8–13", "预热\n11/14", "大促\n11/15–17", "大促后\n11/18–28"]
cart_rate = [5.49, 15.06, 20.84, 39.94, 15.57]   # 浏览→加购
buy_rate  = [60.00, 47.12, 24.65, 37.10, 50.33]  # 加购后购买率
overall   = [8.29, 7.14, 5.18, 15.69, 7.89]      # 整体转化
direct    = [60.27, 0.67, 0.78, 5.55, 0.73]      # 直接购买占比

colors = ["#9E9E9E", "#4F81BD", "#E89923", "#C0504D", "#4F81BD"]

# ---------- 图 2：三个转化率，五段 ----------
panels = [
    ("浏览 → 加购",   cart_rate, 45, False),
    ("加购后购买率",  buy_rate,  70, True),
    ("整体转化",      overall,   20, True),
]

fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))

for ax, (title, vals, ymax, mark_bad) in zip(axes, panels):
    bars = ax.bar(periods, vals, color=colors)

    if mark_bad:                      # 预热/大促的购买数据缺失 → 斜线标灰
        for idx in (2, 3):
            bars[idx].set_hatch("///")
            bars[idx].set_alpha(0.45)

    ax.axhline(vals[1], linestyle="--", color="#555555", linewidth=1)   # 基线 = 11/8–13
    ax.set_title(title)
    ax.set_ylim(0, ymax)

    for i, v in enumerate(vals):
        ax.text(i, v + ymax * 0.02, f"{v:.1f}%", ha="center", fontsize=9)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)

fig.suptitle("大促把加购率推高 2.65 倍；大促后回到基线水平", fontsize=14)
plt.tight_layout()
plt.savefig("output/figures/fig2_period_rates.png", dpi=150)
plt.show()

# ---------- 图 3：直接购买占比（11/8 埋点口径变更） ----------
fig, ax = plt.subplots(figsize=(10, 4.5))
bars = ax.bar(periods, direct, color=colors)

for idx in (2, 3):                    # 购买数据缺失的期间同样标灰
    bars[idx].set_hatch("///")
    bars[idx].set_alpha(0.45)

ax.set_title("「直接购买占比」在 11/8 骤降：60.3% → 0.7%（埋点口径变更）")
ax.set_ylabel("购买用户中未加购的比例 (%)")
ax.set_ylim(0, 70)

for i, v in enumerate(direct):
    ax.text(i, v + 1.2, f"{v:.2f}%", ha="center", fontsize=9)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig("output/figures/fig3_direct_buy_share.png", dpi=150)
plt.show()

print("已保存 fig2_period_rates.png 和 fig3_direct_buy_share.png")