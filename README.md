# Kiro Quant - 統一量化交易系統

一套系統走天下，自動識別香港和美國市場時段。

## 核心功能

- 🌍 **市場自動識別** - HK/US 市場自動切換
- 📊 **統一交易引擎** - V3 架構，支援港股美股
- 🤖 **ML Meta-labeling** - 機器學習信號過濾
- 🔒 **風險管理** - 完善的風控機制
- 📈 **20年歷史數據** - HK/US 股票parquet格式

## 快速開始

```bash
# 測試市場識別
python3 engine/market_router.py

# 啟動交易系統
python3 unified_launcher.py
```

## 目錄結構

```
kiro-quant/
├── engine/                 # 交易引擎核心
│   ├── market_router.py   # 市場識別
│   ├── core/             # 主循環、連接器
│   ├── risk/             # 風控
│   ├── features/         # 特徵工程
│   └── ml/               # ML 推理
├── ml/
│   ├── meta_labeling/    # M1-M10 流水線
│   └── training/          # 模型訓練
├── data/storage/          # 20年歷史數據
└── unified_launcher.py    # 統一啟動器
```

## 市場時段

| 時間 (HKT) | 市場 |
|-----------|------|
| 09:30 - 16:00 | 🟢 港股交易 |
| 21:30 - 04:00 | 🟢 美股交易 |
| 其他時間 | ⭕ 休市 |

## 文檔

詳細使用說明見 [SKILL.md](SKILL.md)
