# Kiro Quant - Unified Trading System

## 概述

一套系統走天下，自動識別香港和美國市場時段。

## 目錄結構

```
kiro-quant-unified/
├── engine/                 # 交易引擎核心
│   ├── market_router.py   # 市場識別路由器
│   ├── core/              # 主循環、連接器
│   ├── risk/              # 風控模塊
│   ├── features/          # 特徵工程
│   └── signals/           # 信號生成
├── data/                  # 數據存儲
│   ├── hk/                # 港股數據
│   ├── us/                # 美股數據
│   └── storage/           # Parquet 歷史數據
├── ml/                    # 機器學習
│   ├── training/          # 模型訓練
│   ├── meta_labeling/     # Meta-labeling 流水線
│   └── models/            # 模型存檔
├── ops/                   # 運維中心
│   ├── scripts/           # 工具脚本
│   ├── monitor/           # 健康檢查
│   └── reports/           # 狀態彙報
├── research/              # 研究實驗室
│   └── backtests/         # 回測框架
├── config/
│   └── markets.json       # 市場配置
└── unified_launcher.py    # 統一啟動器
```

## 市場識別邏輯

| HKT 時間 | 市場狀態 | 交易標的 |
|---------|---------|---------|
| 09:30 - 12:00 | 🟢 HK 主板 | 港股 |
| 12:00 - 13:00 | 🟡 HK 午休 | 觀察 |
| 13:00 - 16:00 | 🟢 HK 下午 | 港股 |
| 16:01 - 21:29 | 🔵 US 前準備 | 觀察 |
| 21:30 - 04:00 | 🟢 US 主板 | 美股 |
| 週六日 | ⭕ 休市 | 無 |

## 快速開始

```bash
# 測試市場識別
python3 engine/market_router.py

# 啟動統一系統
python3 unified_launcher.py
```

## Cron Job 設計

只需要 2 個 cron jobs：

| Job | Schedule | 職責 |
|-----|----------|------|
| Market Router | `*/30 9-16,21-4 * * 1-5` | 全自動市場切換交易 |
| Meta-labeling | `0 6 * * 1-5` | 每日模型更新 |

## 部門職責

1. **engine/** - 交易執行
2. **data/** - 數據管理
3. **ml/** - 模型訓練
4. **ops/** - 監控運維
5. **research/** - 策略研究

## 遷移計劃

從 `kiro-quant-v3` 和 `kiro-quant` 合併而來：

- [x] 創建新目錄結構
- [x] 實現市場路由器
- [ ] 遷移交易引擎核心
- [ ] 統一數據格式
- [ ] 整合 ML 流水線
- [ ] 設置 Cron Jobs
