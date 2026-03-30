---
name: kiro-quant
description: |
  Unified Kiro Quant trading system - auto-detects HK/US markets.
  Use this when:
  - Starting trading system (HK or US market)
  - Checking market status
  - Trading with unified launcher
  - Model training and meta-labeling
---

# Kiro Quant - 統一量化交易系統

## 系統概述

一套系統走天下，自動識別香港和美國市場時段。

```
kiro-quant/
├── engine/                 # 交易引擎核心
│   ├── market_router.py   # 市場識別路由器
│   ├── core/             # 主循環、連接器
│   ├── risk/             # 風控模塊
│   ├── features/         # 特徵工程
│   └── ml/               # ML 推理
├── ml/
│   ├── meta_labeling/    # Meta-labeling M1-M10 流水線
│   └── training/          # 模型訓練
├── data/storage/          # 20年歷史數據 (Parquet)
├── ops/                   # 運維腳本
└── unified_launcher.py    # 統一啟動器
```

---

## 快速開始

### 1. 測試市場識別

```bash
cd ~/.openclaw/workspace-quant/kiro-quant
python3 engine/market_router.py
```

輸出範例：
```json
{
  "market": "hk",
  "timestamp_hkt": "2026-03-30T09:35:00+08:00",
  "hk_enabled": true,
  "us_enabled": false,
  "can_trade": true
}
```

### 2. 啟動統一交易系統

```bash
cd ~/.openclaw/workspace-quant/kiro-quant
python3 unified_launcher.py
```

系統會自動：
1. 檢測當前市場（HK/US）
2. 加載相應的股票列表
3. 初始化 V3 交易引擎

---

## 市場時段

| HKT 時間 | 市場 | 狀態 |
|---------|------|------|
| 09:30 - 12:00 | 🇭🇰 HK 主板 | 🟢 交易 |
| 12:00 - 13:00 | 🇭🇰 HK 午休 | 🟡 觀察 |
| 13:00 - 16:00 | 🇭🇰 HK 下午 | 🟢 交易 |
| 21:30 - 04:00 | 🇺🇸 US 主板 | 🟢 交易 |
| 其他時間 | - | ⭕ 休市 |

---

## 目錄職責

| 目錄 | 用途 |
|------|------|
| `engine/core/` | 主循環 (`main_loop.py`)、Futu 連接器 (`futu_connector.py`) |
| `engine/risk/` | 風控 (`manager.py`) |
| `engine/features/` | 特徵生成 (`indicators.py`) |
| `engine/ml/` | ML meta-labeling 推理 (`meta_gate.py`) |
| `ml/meta_labeling/` | M1-M10 訓練流水線 |
| `data/storage/base_20y/` | 20年 HK/US 股票歷史數據 |

---

## 環境變量

| 變量 | 預設值 | 用途 |
|------|--------|------|
| `FUTU_OPEND_HOST` | `192.168.128.135` | FutuOpenD 地址 |
| `FUTU_OPEND_PORT` | `11113` | FutuOpenD 端口 |
| `ENABLE_META_LABELING` | `1` | 啟用 ML meta-labeling |
| `META_LABELING_MODE` | `us_sim` | Meta-labeling 模式 |
| `META_THRESHOLD` | `0.50` | Meta 信心度門檻 |

---

## Cron Jobs

只需 2 個 cron jobs：

| Job | Schedule | Command |
|-----|----------|---------|
| Market Router | `*/30 9-16,21-4 * * 1-5` | `python3 unified_launcher.py` |
| Meta-labeling | `0 6 * * 1-5` | `python3 ml/meta_labeling/train_and_export_model.py` |

---

## 常見操作

### 檢查市場狀態

```bash
python3 engine/market_router.py
```

### 測試 V3 引擎

```bash
cd engine
python3 -c "from core.main_loop import LiveTradingLoop; print('OK')"
```

### 查看持倉

```bash
python3 check_positions.py --env simulated
```

### 查看訂單

```bash
python3 check_orders.py --env simulated
```

---

## 故障排查

### FutuOpenD 連接問題

檢查 OpenD 是否運行：
```bash
ss -tlnp | grep 11113
ps aux | grep FutuOpenD
```

修復 `.env` 中的 `FUTU_OPEND_HOST`：
- WSL IP: `192.168.128.135`
- 或本地: `127.0.0.1`

### ML Meta-labeling 不工作

檢查環境變量：
```bash
echo $ENABLE_META_LABELING  # 應該是 1
echo $META_LABELING_MODE    # 應該是 us_sim
```

---

## 部門結構

| 部門 | 負責範圍 |
|------|---------|
| **engine/** | 交易執行、風控、特徵 |
| **ml/** | 模型訓練、實驗 |
| **data/** | 數據存儲、獲取 |
| **ops/** | 監控、彙報 |

---

## 更新日誌

### 2026-03-30 統一重構
- ✅ 合併 HK/US 系統為統一架構
- ✅ 市場自動識別 (`market_router.py`)
- ✅ 單一 launcher 處理所有市場
- ✅ 部門清晰分工
