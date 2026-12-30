-- DWS 销售指标口径（纯 SQL 版，等价于 transform_clean.py 里的 pandas 实现）
-- 适用：SQLite / MySQL 均可运行

-- 1. 看 DWD 明细
SELECT * FROM dwd_order_detail;

-- 2. 按日期汇总指标
SELECT
    DATE(order_time)            AS order_date,   -- 日期维度
    COUNT(DISTINCT order_id)    AS order_count,  -- 去重订单数
    COUNT(DISTINCT user_id)     AS user_count,   -- 下单用户数
    SUM(amount)                 AS total_sales,  -- 销售额
    ROUND(AVG(amount), 2)       AS avg_price     -- 客单价
FROM dwd_order_detail
GROUP BY DATE(order_time)
ORDER BY order_date;

-- 3. 商品维度：哪些商品卖得最好
SELECT
    goods_name,
    COUNT(DISTINCT order_id) AS order_count,
    SUM(amount)              AS total_sales
FROM dwd_order_detail
GROUP BY goods_name
ORDER BY total_sales DESC;
