# step10_build_mart.py —— 建分析宽表（给 LLM 查的"小数据库"）
import duckdb

PATH = "data/raw/2019-Nov.csv"
con = duckdb.connect()

mart = con.execute(f"""
    WITH fs AS (
        SELECT user_id,
               min(substr(CAST(event_time AS VARCHAR), 1, 10)) AS 首见
        FROM '{PATH}'
        GROUP BY user_id
    ),
    ev AS (
        SELECT user_id, event_type,
               substr(CAST(event_time AS VARCHAR), 1, 10) AS d
        FROM '{PATH}'
    )
    SELECT ev.d AS 日期,
           ev.event_type AS 事件,
           CASE WHEN ev.d = fs.首见 THEN '新客' ELSE '老客' END AS 类型,
           count(DISTINCT ev.user_id) AS 人数
    FROM ev
    JOIN fs ON ev.user_id = fs.user_id
    GROUP BY 1, 2, 3
    ORDER BY 1, 2, 3
""").df()

mart.to_csv("output/mart_daily.csv", index=False)

print("宽表行数:", len(mart))
print(mart.head(12).to_string(index=False))
print("\n已保存到 output/mart_daily.csv")