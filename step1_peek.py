# step1_peek.py —— 数据体检
# 目的：不把 5.5GB 全读进内存，只用 SQL 问它几个问题

import duckdb

PATH = "data/raw/2019-Nov.csv"
con = duckdb.connect()

# ① 先看列名 —— 这一步很快，用来确认字段对不对
print("=== 列名 ===")
print(con.execute(f"SELECT * FROM '{PATH}' LIMIT 0").df().columns.tolist())

# ② 看前 3 行长什么样
print("\n=== 前 3 行 ===")
print(con.execute(f"SELECT * FROM '{PATH}' LIMIT 3").df())

# ③ 全局统计 —— 这一步要扫全文件，最慢
print("\n=== 统计 ===")
row = con.execute(f"""
    SELECT count(*),
           min(CAST(event_time AS VARCHAR)),
           max(CAST(event_time AS VARCHAR)),
           count(DISTINCT user_id)
    FROM '{PATH}'
""").fetchone()

print("总行数     :", row[0])
print("最早时间   :", row[1])
print("最晚时间   :", row[2])
print("独立用户数 :", row[3])

# ④ 事件类型分布
print("\n=== 事件类型分布 ===")
print(con.execute(f"""
    SELECT event_type, count(*) AS n
    FROM '{PATH}'
    GROUP BY 1
    ORDER BY 2 DESC
""").df())
