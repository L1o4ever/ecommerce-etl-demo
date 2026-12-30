# -*- coding: utf-8 -*-
"""第二步：转换（Transform）
ODS 原始层 -> DWD 明细层（清洗）-> DWS 汇总层（指标）

清洗规则（面试要能逐条讲清楚为什么这么做）：
1. 完全重复的记录去重：同一订单被抓取两次，会造成销售额虚高。
2. order_time 为空剔除：没有时间就无法落到日期维度，指标算不准。
3. amount 为空剔除：金额缺失无法参与求和/均值。
4. amount <= 0 剔除：负数是退款冲正或录入错误，不能算进销售流水。
5. order_id 为空剔除：主键缺失，无法用 nunique 统计订单数。
"""
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "data" / "etl.db"


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """按规则逐条清洗，打印每一步扣掉的条数，方便核对。"""
    rows = len(df)

    df = df.drop_duplicates()
    print(f"  1. 去重：{rows} -> {len(df)} 行，去掉 {rows - len(df)} 条重复")
    rows = len(df)

    df = df.dropna(subset=["order_time"])
    print(f"  2. 剔除时间为空：{rows} -> {len(df)} 行")
    rows = len(df)

    df = df.dropna(subset=["amount"])
    print(f"  3. 剔除金额为空：{rows} -> {len(df)} 行")
    rows = len(df)

    df = df[df["amount"] > 0]
    print(f"  4. 剔除金额<=0（异常/退款）：{rows} -> {len(df)} 行")
    rows = len(df)

    df = df.dropna(subset=["order_id"])
    print(f"  5. 剔除订单号为空：{rows} -> {len(df)} 行")

    return df.reset_index(drop=True)


def build_dws(df: pd.DataFrame) -> pd.DataFrame:
    """DWS：按日期汇总业务指标。"""
    df = df.copy()
    df["order_date"] = pd.to_datetime(df["order_time"]).dt.date

    dws = (
        df.groupby("order_date")
        .agg(
            order_count=("order_id", "nunique"),   # 去重订单数
            user_count=("user_id", "nunique"),     # 下单用户数
            total_sales=("amount", "sum"),         # 销售额
            avg_price=("amount", "mean"),          # 客单价
        )
        .reset_index()
    )
    dws["avg_price"] = dws["avg_price"].round(2)
    return dws


def main() -> None:
    with sqlite3.connect(DB) as conn:
        ods = pd.read_sql("SELECT * FROM ods_order", conn)

        print(f"[Transform] ODS 原始数据 {len(ods)} 行，开始清洗：")
        dwd = clean(ods)

        # 落 DWD 明细层：既写库，也导出一份 csv 方便看
        dwd.to_sql("dwd_order_detail", conn, if_exists="replace", index=False)
        dwd.to_csv(BASE / "data" / "dwd_order_detail.csv",
                   index=False, encoding="utf-8-sig")
        print(f"[Load] DWD 明细 {len(dwd)} 行 -> dwd_order_detail")

        dws = build_dws(dwd)
        dws.to_sql("dws_sale_metric", conn, if_exists="replace", index=False)
        dws.to_csv(BASE / "result" / "dws_sale_metric.csv",
                   index=False, encoding="utf-8-sig")

    print(f"[Load] DWS 指标 {len(dws)} 行 -> dws_sale_metric\n")
    print("按日期销售指标：")
    print(dws.to_string(index=False))


if __name__ == "__main__":
    main()
