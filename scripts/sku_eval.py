#!/usr/bin/env python3
"""
SKU採算計算ツール
=================

越境EC（Shopee/Lazada）向けのSKU採算性を計算し、出品可否を判定する。

使用方法:
    python scripts/sku_eval.py --in templates/sku_profitability_template.csv --out out/sku_eval_result.csv

オプション:
    --in       入力CSVファイルパス（必須）
    --out      出力CSVファイルパス（必須）
    --config   設定ファイルパス（デフォルト: config/fees.yaml）
    --verbose  詳細出力モード
"""

import argparse
import csv
import sys
from pathlib import Path
from typing import Optional

# PyYAMLがインストールされていない環境でも動作するようにフォールバック
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


def load_config(config_path: str) -> dict:
    """設定ファイルを読み込む"""
    if not YAML_AVAILABLE:
        print("警告: PyYAMLがインストールされていません。デフォルト値を使用します。")
        print("      pip install pyyaml でインストールしてください。")
        return get_default_config()

    config_file = Path(config_path)
    if not config_file.exists():
        print(f"警告: 設定ファイルが見つかりません: {config_path}")
        print("      デフォルト値を使用します。")
        return get_default_config()

    with open(config_file, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def get_default_config() -> dict:
    """デフォルト設定を返す"""
    return {
        'platform_fees': {
            'shopee': {
                'commission_rate': 0.08,
                'transaction_fee_rate': 0.02,
            },
            'lazada': {
                'commission_rate': 0.08,
                'transaction_fee_rate': 0.02,
            }
        },
        'payment': {
            'payment_fee_rate': 0.02,
            'fx_cost_rate': 0.01,
        },
        'operation': {
            'default_ads_rate': 0.10,
            'default_return_reserve_rate': 0.05,
        },
        'thresholds': {
            'min_profit_jpy': 1000,
            'min_profit_rate': 0.15,
            'min_aov_jpy': 6000,
        }
    }


def calculate_sku_profitability(row: dict, config: dict, verbose: bool = False) -> dict:
    """
    1SKUの採算性を計算する

    Args:
        row: CSVの1行（dict形式）
        config: 設定辞書
        verbose: 詳細出力フラグ

    Returns:
        計算結果を追加したdict
    """
    result = row.copy()

    # 入力値の取得（数値変換）
    selling_price = float(row.get('selling_price_jpy', 0))
    cost_price = float(row.get('cost_price_jpy', 0))
    international_shipping = float(row.get('international_shipping_jpy', 0))
    domestic_shipping = float(row.get('domestic_shipping_jpy', 0))
    other_cost = float(row.get('other_cost_jpy', 0))

    # 手数料率の取得（CSV優先、なければconfig）
    platform_fee_rate = float(row.get('platform_fee_rate', 0)) or \
                       config['platform_fees']['shopee']['commission_rate']
    payment_fee_rate = float(row.get('payment_fee_rate', 0)) or \
                      config['payment']['payment_fee_rate']
    fx_cost_rate = float(row.get('fx_cost_rate', 0)) or \
                  config['payment']['fx_cost_rate']
    ads_rate = float(row.get('ads_rate', 0)) or \
              config['operation']['default_ads_rate']
    return_reserve_rate = float(row.get('return_reserve_rate', 0)) or \
                         config['operation']['default_return_reserve_rate']

    # 閾値の取得
    min_profit_threshold = float(row.get('min_profit_threshold_jpy', 0)) or \
                          config['thresholds']['min_profit_jpy']
    min_profit_rate_threshold = float(row.get('min_profit_rate_threshold', 0)) or \
                               config['thresholds']['min_profit_rate']
    min_aov = config['thresholds']['min_aov_jpy']

    # 計算
    total_rate = platform_fee_rate + payment_fee_rate + fx_cost_rate + ads_rate + return_reserve_rate
    rate_based_cost = selling_price * total_rate
    total_cost = cost_price + international_shipping + domestic_shipping + other_cost + rate_based_cost
    contribution_profit = selling_price - total_cost
    contribution_profit_rate = contribution_profit / selling_price if selling_price > 0 else 0

    # 出品可否判定
    reasons = []
    is_listable = True

    if selling_price < min_aov:
        is_listable = False
        reasons.append(f"AOV下限未達({selling_price:.0f}円<{min_aov:.0f}円)")

    if contribution_profit < min_profit_threshold:
        is_listable = False
        reasons.append(f"貢献利益未達({contribution_profit:.0f}円<{min_profit_threshold:.0f}円)")

    if contribution_profit_rate < min_profit_rate_threshold:
        is_listable = False
        reasons.append(f"利益率未達({contribution_profit_rate*100:.1f}%<{min_profit_rate_threshold*100:.0f}%)")

    if is_listable:
        listable_reason = "基準クリア"
    else:
        listable_reason = "; ".join(reasons)

    # 結果をdictに追加
    result['rate_based_cost_jpy'] = round(rate_based_cost, 2)
    result['total_cost_jpy'] = round(total_cost, 2)
    result['contribution_profit_jpy'] = round(contribution_profit, 2)
    result['contribution_profit_rate'] = round(contribution_profit_rate, 4)
    result['is_listable'] = is_listable
    result['listable_reason'] = listable_reason

    if verbose:
        print(f"\n--- {row.get('sku_name', 'N/A')} ---")
        print(f"  売価: {selling_price:,.0f}円")
        print(f"  総コスト: {total_cost:,.0f}円")
        print(f"  貢献利益: {contribution_profit:,.0f}円 ({contribution_profit_rate*100:.1f}%)")
        print(f"  出品可否: {'可' if is_listable else '不可'} - {listable_reason}")

    return result


def process_csv(input_path: str, output_path: str, config: dict, verbose: bool = False) -> dict:
    """
    CSVファイルを処理する

    Returns:
        処理結果のサマリー
    """
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.exists():
        raise FileNotFoundError(f"入力ファイルが見つかりません: {input_path}")

    # 出力ディレクトリの作成
    output_file.parent.mkdir(parents=True, exist_ok=True)

    results = []
    summary = {
        'total': 0,
        'listable': 0,
        'not_listable': 0,
        'total_potential_profit': 0,
    }

    # CSV読み込み
    with open(input_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

        for row in reader:
            # 空行スキップ
            if not row.get('sku_id'):
                continue

            result = calculate_sku_profitability(row, config, verbose)
            results.append(result)

            summary['total'] += 1
            if result['is_listable']:
                summary['listable'] += 1
                summary['total_potential_profit'] += result['contribution_profit_jpy']
            else:
                summary['not_listable'] += 1

    # 出力フィールドの定義
    output_fields = fieldnames + [
        'rate_based_cost_jpy',
        'total_cost_jpy',
        'contribution_profit_jpy',
        'contribution_profit_rate',
        'is_listable',
        'listable_reason',
    ]

    # CSV書き込み
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(results)

    return summary


def print_summary(summary: dict):
    """サマリーを出力する"""
    print("\n" + "=" * 50)
    print("採算計算結果サマリー")
    print("=" * 50)
    print(f"  総SKU数:        {summary['total']}")
    print(f"  出品可:         {summary['listable']}")
    print(f"  出品不可:       {summary['not_listable']}")
    if summary['listable'] > 0:
        print(f"  潜在貢献利益:   {summary['total_potential_profit']:,.0f}円（出品可SKU合計）")
    print("=" * 50)


def main():
    parser = argparse.ArgumentParser(
        description='SKU採算計算ツール - 越境EC向け',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  python scripts/sku_eval.py --in templates/sku_profitability_template.csv --out out/sku_eval_result.csv
  python scripts/sku_eval.py --in data.csv --out result.csv --config config/fees.yaml --verbose
        """
    )

    parser.add_argument(
        '--in', dest='input_file', required=True,
        help='入力CSVファイルパス'
    )
    parser.add_argument(
        '--out', dest='output_file', required=True,
        help='出力CSVファイルパス'
    )
    parser.add_argument(
        '--config', dest='config_file', default='config/fees.yaml',
        help='設定ファイルパス（デフォルト: config/fees.yaml）'
    )
    parser.add_argument(
        '--verbose', '-v', action='store_true',
        help='詳細出力モード'
    )

    args = parser.parse_args()

    print("SKU採算計算ツール v0.1.0")
    print("-" * 30)
    print(f"入力: {args.input_file}")
    print(f"出力: {args.output_file}")
    print(f"設定: {args.config_file}")

    try:
        config = load_config(args.config_file)
        summary = process_csv(args.input_file, args.output_file, config, args.verbose)
        print_summary(summary)
        print(f"\n結果を保存しました: {args.output_file}")

        # 出品不可が1件以上あれば警告
        if summary['not_listable'] > 0:
            print(f"\n注意: 出品不可のSKUが {summary['not_listable']} 件あります。")
            print("      詳細は出力ファイルの 'listable_reason' 列を確認してください。")

        return 0

    except FileNotFoundError as e:
        print(f"\nエラー: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\nエラー: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
