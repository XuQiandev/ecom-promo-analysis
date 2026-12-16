# step12_verify.py —— 执行 LLM 给出的验证 SQL
import json
import duckdb

# 1. 读 LLM 的假设
with open("output/llm_hypotheses.json", encoding="utf-8") as f:
    hyg = json.load(f)["hypotheses"]

# 2. 把宽表加载进 DuckDB
con = duckdb.connect()
con.execute("CREATE TABLE mart_daily AS SELECT * FROM 'output/mart_daily.csv'")

results = []

for h in hyg:
    print("=" * 70)
    print(f"假设 {h['id']}: {h['title']}")
    print(f"预期: {h['expected_if_true']}")
    print("-" * 70)

    try:
        df = con.execute(h["verify_sql"]).df()
        print(f"结果（{len(df)} 行）:")
        print(df.to_string(index=False))

        results.append({
            "id": h["id"],
            "title": h["title"],
            "status": "ok",
            "rows": len(df),
            "result": df.to_dict(orient="records"),
        })
    except Exception as e:
        print("SQL 执行失败:", e)
        results.append({
            "id": h["id"],
            "title": h["title"],
            "status": "error",
            "error": str(e),
        })

with open("output/hypothesis_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2, default=str)

print("\n结果已保存到 output/hypothesis_results.json")