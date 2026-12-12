# step5_period_funnel.py —— 大促 vs 平日 的漏斗对比
import duckdb

PATH = "data/raw/2019-Nov.csv"
con = duckdb.connect()

df = con.execute(f"""
    WITH t AS (
        SELECT user_id,
               event_type,
               substr(CAST(event_time AS VARCHAR), 1, 10) AS d
        FROM '{PATH}'
        WHERE substr(CAST(event_time AS VARCHAR), 1, 10)
              BETWEEN '2019-11-15' AND '2019-11-28'
    )
    SELECT
        CASE
            WHEN d BETWEEN '2019-11-15' AND '2019-11-17' THEN 'A_大促'
            ELSE 'B_平日'
        END AS 分组,
        count(DISTINCT CASE WHEN event_type = 'view'     THEN user_id END) AS 浏览,
        count(DISTINCT CASE WHEN event_type = 'cart'     THEN user_id END) AS 加购,
        count(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS 购买
    FROM t
    GROUP BY 分组
    ORDER BY 分组
""").df()

print(df)