# 电商离线 ETL 与数仓分层模拟项目

用 Python + SQL 复刻企业里「原始数据 → 清洗 → 指标汇总」的离线数据开发日常流程，
按数仓分层思想组织：**ODS → DWD → DWS**。

## 技术栈

- Python 3.14 / pandas
- SQLite（本地文件数据库，零配置；换成 MySQL 只需改连接串）
- Git

## 目录结构

```
ecommerce-etl-demo/
├── data/
│   ├── raw_data.csv          # 原始数据（含脏数据）
│   ├── etl.db                # SQLite 库：ods_order / dwd_order_detail / dws_sale_metric
│   └── dwd_order_detail.csv  # 清洗后明细导出
├── script/
│   ├── extract_load.py       # 抽取 + 落 ODS
│   ├── transform_clean.py    # 清洗 + DWD + DWS 指标
│   └── sql/dws_metric.sql    # 纯 SQL 版指标口径
├── result/
│   └── dws_sale_metric.csv   # 按日期汇总的销售指标
└── doc/
```

## 分层说明

| 层 | 表名 | 作用 |
| --- | --- | --- |
| ODS | `ods_order` | 原始数据原样落地，保留脏数据，便于回溯 |
| DWD | `dwd_order_detail` | 清洗后的订单明细，去重、过滤异常 |
| DWS | `dws_sale_metric` | 按日期的销售指标汇总，供报表使用 |

## 清洗规则

1. **完全重复记录去重**：同一订单被重复采集会让销售额虚高。
2. **剔除 `order_time` 为空**：无时间无法落到日期维度，指标会失真。
3. **剔除 `amount` 为空**：金额缺失无法参与求和、均值计算。
4. **剔除 `amount <= 0`**：负数为退款冲正或录入错误，不能计入销售流水。
5. **剔除 `order_id` 为空**：主键缺失无法统计去重订单数。

## 运行方式

```bash
# 1. 抽取原始数据到 ODS
python script/extract_load.py

# 2. 清洗到 DWD，并生成 DWS 指标
python script/transform_clean.py
```

输出示例：

```
1. 去重：8 -> 7 行，去掉 1 条重复
2. 剔除时间为空：7 -> 6 行
3. 剔除金额为空：6 -> 5 行
4. 剔除金额<=0（异常/退款）：5 -> 4 行
5. 剔除订单号为空：4 -> 4 行

order_date  order_count  user_count  total_sales  avg_price
2027-01-01            2           2        427.0      213.5
2027-01-02            1           1         59.0       59.0
2027-01-04            1           1        159.0      159.0
```

## 可讲的优化点（面试用）

- 去重为什么放在最前面：先去重再过滤，避免重复行影响后面每一步的计数核对。
- 为什么分层：原始层保留可追溯性，明细层口径统一，汇总层只为报表服务，改口径不用动源数据。
- 幂等性：`if_exists="replace"` + 全量重跑，保证任意次执行结果一致。

## 后续可扩展

- 接入真实数据集（Kaggle 电商数据集），数据量上到百万行后观察性能。
- 换成 MySQL，练习建表、索引、分区。
- 换成 Spark SQL，做数据倾斜处理与调优。
- 加调度脚本（Windows 计划任务 / crontab）模拟每日定时跑批。
