# step8_three_period.py —— 分段对比（含 11/8 结构跳变后的五段版本）
import duckdb

PATH = "data/raw/2019-Nov.csv"
con = duckdb.connect()

df = con.execute(f"""
    WITH ev AS (
        SELECT user_id, event_type,
               substr(CAST(event_time AS VARCHAR), 1, 10) AS d
        FROM '{PATH}'
        WHERE substr(CAST(event_time AS VARCHAR), 1, 10)
              BETWEEN '2019-11-01' AND '2019-11-28'
    ),
    agg AS (
        SELECT
            CASE
                WHEN d <= '2019-11-07' THEN '0_早期'
                WHEN d <= '2019-11-13' THEN '1_基线'
                WHEN d  = '2019-11-14' THEN '2_预热'
                WHEN d <= '2019-11-17' THEN '3_大促'
                ELSE                        '4_大促后'
            END AS 期间,
            count(DISTINCT d) AS 天数,
            count(DISTINCT CASE WHEN event_type = 'view'     THEN user_id END) AS 浏览,
            count(DISTINCT CASE WHEN event_type = 'cart'     THEN user_id END) AS 加购,
            count(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS 购买
        FROM ev
        GROUP BY 期间
    )
    SELECT
        期间, 天数, 浏览, 加购, 购买,
        ROUND(浏览 * 1.0 / 天数, 0)   AS 日均浏览,
        ROUND(加购 * 100.0 / 浏览, 2) AS 加购率,
        ROUND(购买 * 100.0 / 加购, 2) AS 成交率,
        ROUND(购买 * 100.0 / 浏览, 2) AS 整体转化
    FROM agg
    ORDER BY 期间
""").df()

df.to_csv("output/period_summary.csv", index=False)

print(df.to_string(index=False))