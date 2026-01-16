# 越境EC運用OS v0

越境EC（Shopee/Lazada）の運用を「事故死回避・再現性・3時間/日固定」で立ち上げるための運用システム。

## 概要

- **対象**: Shopee / Lazada での越境EC運用
- **目標**: Day30で黒字SKU3本、Day90で月利100万円の再現性
- **制約**: 毎日3時間（13:00-14:30 / 16:00-17:30）の固定稼働
- **原則**: 法令遵守・事故死回避を最優先

## ファイル構成

```
/
├── docs/
│   ├── OPERATING_SYSTEM_v0.md    # 全体像、Day0-7時間割
│   ├── SOP_v0.md                 # 標準作業手順書
│   ├── PROFIT_TEMPLATE_GUIDE.md  # 採算テンプレガイド
│   ├── KPI_RULES.md              # KPIルール定義
│   ├── RISK_REGISTER.md          # リスク台帳
│   ├── OUTSOURCING_PLAN_v0.md    # 外注導入計画
│   └── NEXT_UPDATE_v1_1.md       # SBC導線情報受領後の更新ガイド
├── templates/
│   ├── sku_profitability_template.csv  # SKU採算テンプレート
│   └── kpi_dashboard.md                # KPIダッシュボード
├── scripts/
│   └── sku_eval.py               # 採算計算CLIツール
├── config/
│   └── fees.yaml                 # 手数料設定（差し替え前提）
└── out/                          # 出力ファイル格納
```

## クイックスタート

### 1. まず読むドキュメント

1. `docs/OPERATING_SYSTEM_v0.md` - 全体像と禁止事項の理解
2. `docs/SOP_v0.md` - 作業手順の把握
3. `docs/RISK_REGISTER.md` - リスクの認識

### 2. 採算計算ツールの使い方

```bash
# 依存パッケージのインストール（オプション）
pip install pyyaml

# 採算計算の実行
python scripts/sku_eval.py \
    --in templates/sku_profitability_template.csv \
    --out out/sku_eval_result.csv

# 詳細出力モード
python scripts/sku_eval.py \
    --in templates/sku_profitability_template.csv \
    --out out/sku_eval_result.csv \
    --verbose
```

### 3. 手数料設定の更新

SBC導線から手数料情報が届いたら:

1. `config/fees.yaml` を編集
2. `scripts/sku_eval.py` を再実行
3. `docs/NEXT_UPDATE_v1_1.md` のチェックリストに従って更新

## 重要な注意事項

### 絶対禁止

- 模倣品・偽ブランド品の出品
- 商標侵害（ロゴ・ブランド名の無断使用）
- プラットフォーム規約違反
- 虚偽の原産地表示
- 採算を無視した値下げ競争

### 仮置き値について

以下のパラメータは**推測値**で設定されています。SBC導線から正確な情報が届き次第、差し替えてください:

- プラットフォーム手数料率
- 決済手数料率
- 為替コスト率

詳細は `docs/NEXT_UPDATE_v1_1.md` を参照。

## 損失管理

- 初月損失上限: **-500,000円**
- 広告上限: **-300,000円/月**
- 拡大停止ライン: **累計-250,000円**

これらを超えた場合は、自動的に改善ターンへ移行。

## 外注導入

Day14以降、SOPが安定してから外注を導入。詳細は `docs/OUTSOURCING_PLAN_v0.md` を参照。

## バージョン

- v0.1.0 (2026-01-16): 初版作成

## ライセンス

Private - Internal Use Only
