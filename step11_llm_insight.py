# step11_llm_insight.py —— LLM 归因管线
# 第 1 部分：读四段结果 + 规则异常检测
import os
import json
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

df = pd.read_csv("output/period_summary.csv")
base = df[df["期间"] == "1_大促前"].iloc[0]

metrics = ["加购率", "成交率", "整体转化"]
anomalies = []          # 把异常存进列表，后面要发给模型

print("=== 基线（大促前）===")
for m in metrics:
    print(f"  {m}: {base[m]:.2f}%")

print("\n=== 异常（偏离基线 20% 以上）===")
for _, row in df.iterrows():
    if row["期间"] == "1_大促前":
        continue
    for m in metrics:
        rel = (row[m] - base[m]) / base[m]
        if abs(rel) >= 0.2:
            line = f"{row['期间']} | {m}: {row[m]:.2f}% (基线 {base[m]:.2f}%, {rel*100:+.1f}%)"
            print("  " + line)
            anomalies.append(line)

anomalies_text = "\n".join(anomalies)

# ========== 第 2 部分：调用 DeepSeek ==========

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

system_prompt = "你是一位资深电商数据分析师，擅长用数据提出可验证的业务假设。只输出 JSON，不要输出任何别的文字。"

user_prompt = f"""
【背景】
某 3C 电子产品电商在 2019 年 11 月 15–17 日进行了为期三天的促销。
大促前 = 11/1–11/13，预热日 = 11/14，大促后 = 11/18–11/28。

【四段核心指标】
{df.to_string(index=False)}

【规则检测到的异常】（与「大促前」基线比较，偏离超过 20%）
{anomalies_text}

【可查询的数据表】
表名：mart_daily
字段：
  日期（字符串，如 '2019-11-01'）
  事件（'view' / 'cart' / 'purchase'）
  类型（'新客' / '老客'）
  人数（整数，当天该事件该类型的去重用户数）

【任务】
针对上述异常提出 4–6 个业务假设。每个假设必须：
1. 给出一个能用 SQL 查询 mart_daily 来验证的方法
2. SQL 用 DuckDB 语法，只能查 mart_daily 这一张表
3. 说明「如果假设成立，查询结果应该是什么样」

【输出格式】（严格 JSON）
{{
  "hypotheses": [
    {{
      "id": 1,
      "title": "一句话概括",
      "reasoning": "为什么这可能是原因",
      "verify_sql": "SELECT ... FROM mart_daily ...",
      "expected_if_true": "如果假设成立，查询结果应该……"
    }}
  ]
}}
"""

print("\n正在调用 DeepSeek...")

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