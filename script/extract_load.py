# -*- coding: utf-8 -*-
"""第一步：抽取（Extract）+ 加载（Load）
把 data/raw_data.csv 原样导入 SQLite 的 ODS 层，不做任何加工。
ODS = 原始数据层，保留脏数据，方便回溯问题。
"""
import sqlite3
from pathlib import Path

import pandas as pd

# 定位项目根目录（script 的上一级）
BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw_data.csv"
DB = BASE / "data" / "etl.db"


def main() -> None:
    df = pd.read_csv(RAW, encoding="utf-8")
    print(f"[Extract] 读取原始数据：{len(df)} 行，{len(df.columns)} 列")

    with sqlite3.connect(DB) as conn:
        # if_exists="replace"：每次重跑都重建 ODS 表，保证幂等
        df.to_sql("ods_order", conn, if_exists="replace", index=False)

    print(f"[Load] 已写入 ODS 表 ods_order -> {DB}")


if __name__ == "__main__":
    main()
