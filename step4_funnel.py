# step4_funnel.py —— 三级漏斗（按用户去重）
import duckdb

PATH = "data/raw/2019-Nov.csv"
con = duckdb.connect()

fn = con.execute(f"""
    SELECT
        count(DISTINCT CASE WHEN event_type = 'view'     THEN user_id END) AS 浏览用户,
        count(DISTINCT CASE WHEN event_type = 'cart'     THEN user_id END) AS 加购用户,
        count(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS 购买用户
    FROM '{PATH}'
""").fetchone()

print("浏览用户:", fn[0])
print("加购用户:", fn[1])
print("购买用户:", fn[2])