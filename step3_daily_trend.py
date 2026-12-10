# step3_daily_trend.py —— 画每日事件量趋势图
import os
import duckdb
import pandas as pd
import matplotlib.pyplot as plt

# 让图表能显示中文（不设这几行，中文会全变成方块）
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

PATH = "data/raw/2019-Nov.csv"
CSV = "output/daily_events.csv"

os.makedirs("output/figures", exist_ok=True)

# 算过了就直接读缓存，不用再扫 5.5GB
if os.path.exists(CSV):
    daily = pd.read_csv(CSV)
    print("读取缓存:", CSV)
else:
    con = duckdb.connect()
    daily = con.execute(f"""
        SELECT substr(CAST(event_time AS VARCHAR), 1, 10) AS 日期,
               count(*) AS 事件数
        FROM '{PATH}'
        GROUP BY 日期
        ORDER BY 日期
    """).df()
    daily.to_csv(CSV, index=False)
    print("查询并保存:", CSV)

# 画图
plt.figure(figsize=(13, 5))
plt.plot(daily["日期"], daily["事件数"] / 10000,
         marker="o", linewidth=1.4, color="#2E5A88")

plt.title("2019 年 11 月每日事件量", fontsize=14)
plt.xlabel("日期")
plt.ylabel("事件数（万）")
plt.xticks(rotation=45, fontsize=8)
plt.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("output/figures/fig1_daily_trend.png", dpi=150)
plt.show()

print("图已保存到 output/figures/fig1_daily_trend.png")