# step13_true_funnel.py —— 修正「加购→购买」口径
# 旧口径：购买用户 ÷ 加购用户（可能 >100%，因为有人直接购买）
# 新口径：加购且购买的用户 ÷ 加购用户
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
    u AS (
        SELECT
            CASE
                WHEN d <= '2019-11-07' THEN '0_早期'
                WHEN d <= '2019-11-13' THEN '1_基线'
                WHEN d  = '2019-11-14' THEN '2_预热'
                WHEN d <= '2019-11-17' THEN '3_大促'
                ELSE                        '4_大促后'
            END AS 期间,
            user_id,
            MAX(CASE WHEN event_type = 'view'     THEN 1 ELSE 0 END) AS v,
            MAX(CASE WHEN event_type = 'cart'     THEN 1 ELSE 0 END) AS c,
            MAX(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS p
        FROM ev
        GROUP BY 1, 2
    )
    SELECT
        期间,
        COUNT(*) FILTER (WHERE v = 1) AS 浏览用户,
        COUNT(*) FILTER (WHERE c = 1) AS 加购用户,
        COUNT(*) FILTER (WHERE p = 1) AS 购买用户,
        COUNT(*) FILTER (WHERE c = 1 AND p = 1) AS 加购且购买,
        COUNT(*) FILTER (WHERE p = 1 AND c = 0) AS 购买但未加购,
        ROUND(COUNT(*) FILTER (WHERE c = 1 AND p = 1) * 100.0
              / NULLIF(COUNT(*) FILTER (WHERE c = 1), 0), 2) AS 加购后购买率,
        ROUND(COUNT(*) FILTER (WHERE p = 1 AND c = 0) * 100.0
              / NULLIF(COUNT(*) FILTER (WHERE p = 1), 0), 2) AS 直接购买占比
    FROM u
    GROUP BY 期间
    ORDER BY 期间
""").df()

print(df.to_string(index=False))