import duckdb

PATH = "data/raw/2019-Nov.csv"

con = duckdb.connect()

print("已连接，准备读：", PATH)
row = con.execute(f"""
    SELECT count(*)                                                AS 总行数,
           count(DISTINCT user_id)                                 AS 用户数,
           sum(CASE WHEN brand IS NULL THEN 1 ELSE 0 END)          AS brand缺失,
           sum(CASE WHEN category_code IS NULL THEN 1 ELSE 0 END)  AS category缺失,
           sum(CASE WHEN price IS NULL THEN 1 ELSE 0 END)          AS price缺失,
           sum(CASE WHEN price <= 0 THEN 1 ELSE 0 END)             AS price非正,
           round(min(price), 2)  AS 最低价,
           round(max(price), 2)  AS 最高价,
           round(avg(price), 2)  AS 均价
    FROM '{PATH}'
""").fetchone()

print("总行数      :", row[0])
print("用户数      :", row[1])
print("brand缺失   :", row[2])
print("category缺失:", row[3])
print("price缺失   :", row[4])
print("price非正   :", row[5])
print("最低价      :", row[6])
print("最高价      :", row[7])
print("均价        :", row[8])
print("\n=== 空字符串 vs NULL 检查 ===")

chk = con.execute(f"""
    SELECT sum(CASE WHEN brand = '' THEN 1 ELSE 0 END)          AS brand空串,
           sum(CASE WHEN category_code = '' THEN 1 ELSE 0 END)  AS category空串,
           count(DISTINCT brand)                                AS brand种类数,
           count(DISTINCT category_code)                        AS category种类数
    FROM '{PATH}'
""").fetchone()

print("brand 空字符串   :", chk[0])
print("category 空字符串:", chk[1])
print("brand 种类数     :", chk[2])
print("category 种类数  :", chk[3])

print("\n=== brand 出现最多的 5 个值 ===")
print(con.execute(f"""
    SELECT brand, count(*) AS n
    FROM '{PATH}'
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 5
""").df().to_string(index=False))
print("\n=== 每天事件量 ===")

daily = con.execute(f"""
    SELECT substr(CAST(event_time AS VARCHAR), 1, 10) AS 日期,
           count(*) AS 事件数
    FROM '{PATH}'
    GROUP BY 1
    ORDER BY 1
""").df()

print(daily.to_string(index=False))