# step6_new_vs_old.py —— 拆新客/老客，检验辛普森悖论
import duckdb

PATH = "data/raw/2019-Nov.csv"
con = duckdb.connect()

df = con.execute(f"""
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
        WHERE substr(CAST(event_time AS VARCHAR), 1, 10)
              BETWEEN '2019-11-15' AND '2019-11-28'
    )
    SELECT
        CASE WHEN e.d <= '2019-11-17' THEN 'A_大促' ELSE 'B_平日' END AS 期间,
        CASE WHEN (e.d <= '2019-11-17' AND f.首见 >= '2019-11-15')
               OR (e.d >  '2019-11-17' AND f.首见 >= '2019-11-18')
             THEN '新客' ELSE '老客' END AS 类型,
        count(DISTINCT CASE WHEN e.event_type = 'view'     THEN e.user_id END) AS 浏览,
        count(DISTINCT CASE WHEN e.event_type = 'cart'     THEN e.user_id END) AS 加购,
        count(DISTINCT CASE WHEN e.event_type = 'purchase' THEN e.user_id END) AS 购买
    FROM ev e
    JOIN fs f ON e.user_id = f.user_id
    GROUP BY 期间, 类型
    ORDER BY 期间, 类型
""").df()

print(df.to_string(index=False))