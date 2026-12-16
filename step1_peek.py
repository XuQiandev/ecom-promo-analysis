import duckdb

con = duckdb.connect()
print(con.execute("""
    SELECT substr(CAST(event_time AS VARCHAR), 1, 10) AS 日期,
           count(*) FILTER (WHERE event_type = 'view')     AS 浏览,
           count(*) FILTER (WHERE event_type = 'cart')     AS 加购,
           count(*) FILTER (WHERE event_type = 'purchase') AS 购买
    FROM 'data/raw/2019-Nov.csv'
    GROUP BY 1
    ORDER BY 1
""").df().to_string(index=False))