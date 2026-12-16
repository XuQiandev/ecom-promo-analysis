# step11_llm_insight.py —— LLM 归因管线（原版数据 + 修正口径）
import os
import json
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

df = pd.read_csv("output/period_summary.csv")
base = df[df["期间"] == "1_基线"].iloc[0]

metrics = ["加购率", "整体转化"]
anomalies = []

print("=== 基线（11/8–13）===")
for m in metrics:
    print(f"  {m}: {base[m]:.2f}%")

print("\n=== 异常（偏离基线 20% 以上）===")
for _, row in df.iterrows():
    if row["期间"] == "1_基线":
        continue
    for m in metrics:
        if row["期间"] in ("2_预热", "3_大促") and m == "整体转化":
            continue                      # 购买数据缺失，整体转化不可比
        rel = (row[m] - base[m]) / base[m]
        if abs(rel) >= 0.2:
            line = f"{row['期间']} | {m}: {row[m]:.2f}% (基线 {base[m]:.2f}%, {rel*100:+.1f}%)"
            print("  " + line)
            anomalies.append(line)

anomalies_text = "\n".join(anomalies)

load_dotenv()
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

system_prompt = "你是一位资深电商数据分析师，擅长用数据提出可验证的业务假设。只输出 JSON，不要输出任何别的文字。"

user_prompt = f"""
【背景】
某 3C 电子产品电商在 2019 年 11 月中旬进行为期三天的促销（11/15–17）。
五段划分：0_早期=11/1–7，1_基线=11/8–13，2_预热=11/14，3_大促=11/15–17，4_大促后=11/18–28。

【五段核心指标】
{df.to_string(index=False)}

【数据质量限制】（必须遵守）
1. 11/14–11/17 的 purchase 事件缺失 48 小时：11/14 19:00→11/16 08:00、11/16 16:00→11/17 03:00。
   因此 2_预热、3_大促 两段的「购买/成交/整体转化」类指标不可靠，不要针对它们提假设。
2. 11/8 埋点口径变更：直接购买占比从 60.3% 骤降至 0.7%，0_早期 与之后不可比。
3. 唯一可比的对照：1_基线 vs 4_大促后。

【规则检测到的异常】（与基线比较，偏离 20% 以上）
{anomalies_text}

【可查询的数据表】
表名：mart_daily
字段：日期 / 事件（view/cart/purchase） / 类型（新客/老客） / 人数
注意：11/14–17 的 purchase 数据缺失。

【任务】
针对可信范围内的异常，提出 4–6 个业务假设。每个假设必须：
1. 给出一个能用 SQL 查询 mart_daily 验证的方法
2. SQL 用 DuckDB 语法，只能查 mart_daily 一张表
3. 说明「如果假设成立，查询结果应该是什么样」

【输出格式】（严格 JSON）
{{
  "hypotheses": [
    {{
      "id": 1,
      "title": "一句话概括",
      "reasoning": "为什么可能是这个原因",
      "verify_sql": "SELECT ... FROM mart_daily ...",
      "expected_if_true": "如果假设成立，查询结果应该……"
    }}
  ]
}}
"""

resp = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ],
    response_format={"type": "json_object"},
    temperature=0.3,
)

data = json.loads(resp.choices[0].message.content)

with open("output/llm_hypotheses.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("模型提出的假设数：", len(data["hypotheses"]))
print(json.dumps(data, ensure_ascii=False, indent=2))