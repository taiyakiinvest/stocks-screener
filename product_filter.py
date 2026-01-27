"""
SBC商品選定フィルタ（Amazon仕入→Shopee販売）

商品選定は「売れそう」から入ると失敗する。
最初に固定すべきは事故らない条件（物流・規制・利益）で、
その枠の中だけで売れ筋を拾う。
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class FilterResult(Enum):
    """フィルタ結果"""
    PASS = "PASS"
    FAIL = "FAIL"
    WARN = "WARN"


class FailReason(Enum):
    """除外理由"""
    AIR_SHIPPING_PROHIBITED = "空輸NG品目"
    SIZE_WEIGHT_EXCEEDED = "SLSサイズ・重量超過"
    SHIPPING_UNRELIABLE = "仕入れ確実性不足"
    PROFIT_NEGATIVE = "利益マイナス"
    BRAND_RISK = "権利リスク"


# フィルタ1: 出品禁止・空輸NG品目
PROHIBITED_CATEGORIES = [
    "dangerous_goods",      # 危険物
    "spray",               # スプレー
    "flammable",           # 可燃物
    "battery_internal",    # 電池内蔵品
    "drone",               # ドローン
    "perfume",             # 香水
    "liquid",              # 液体
    "gel",                 # ジェル
    "fresh_food",          # 生鮮
    "plants",              # 動植物
    "magnetic",            # 磁気製品
    "weapons",             # 武器類
    "counterfeit",         # 偽造品
    "trademark_violation", # 権利侵害品
]

PROHIBITED_KEYWORDS = [
    "バッテリー", "電池", "リチウム",
    "スプレー", "エアゾール",
    "香水", "パルファム", "オードトワレ",
    "ライター", "マッチ",
    "ナイフ", "刃物",
    "アルコール", "除菌スプレー",
]


@dataclass
class SLSLimit:
    """SLSサイズ・重量制限"""
    country: str
    max_weight_kg: float
    max_length_cm: float
    max_width_cm: float
    max_height_cm: float
    max_total_cm: float  # 三辺合計


# 国別SLS制限（台湾は厳しめ）
SLS_LIMITS = {
    "TW": SLSLimit(
        country="台湾",
        max_weight_kg=2.0,
        max_length_cm=45,
        max_width_cm=35,
        max_height_cm=25,
        max_total_cm=90,
    ),
    "TH": SLSLimit(
        country="タイ",
        max_weight_kg=5.0,
        max_length_cm=60,
        max_width_cm=50,
        max_height_cm=40,
        max_total_cm=120,
    ),
    "VN": SLSLimit(
        country="ベトナム",
        max_weight_kg=2.0,
        max_length_cm=45,
        max_width_cm=35,
        max_height_cm=25,
        max_total_cm=90,
    ),
}


@dataclass
class Product:
    """商品データ"""
    asin: str
    name: str
    price_jpy: float
    weight_kg: float
    length_cm: float
    width_cm: float
    height_cm: float
    is_prime: bool
    is_fba: bool
    shipping_days: int
    category: str
    brand: Optional[str] = None
    keywords: Optional[list] = None


@dataclass
class ProfitConfig:
    """利益計算設定"""
    markup_rate: float = 1.5          # 出品倍率
    fixed_cost_jpy: float = 300       # 固定費
    weight_cost_per_kg: float = 500   # 重量別固定費（円/kg）
    commission_rate: float = 0.15     # 手数料率


@dataclass
class FilterResultDetail:
    """フィルタ結果詳細"""
    result: FilterResult
    reason: Optional[FailReason] = None
    message: str = ""
    profit_jpy: Optional[float] = None


def filter1_air_shipping(product: Product) -> FilterResultDetail:
    """
    フィルタ1: 出品禁止・空輸NG除外

    ここをミスると売上以前に凍結リスク。
    """
    # カテゴリチェック
    if product.category in PROHIBITED_CATEGORIES:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.AIR_SHIPPING_PROHIBITED,
            message=f"禁止カテゴリ: {product.category}"
        )

    # キーワードチェック
    if product.keywords:
        for keyword in PROHIBITED_KEYWORDS:
            for product_keyword in product.keywords:
                if keyword in product_keyword:
                    return FilterResultDetail(
                        result=FilterResult.FAIL,
                        reason=FailReason.AIR_SHIPPING_PROHIBITED,
                        message=f"禁止キーワード検出: {keyword}"
                    )

    # 商品名チェック
    for keyword in PROHIBITED_KEYWORDS:
        if keyword in product.name:
            return FilterResultDetail(
                result=FilterResult.FAIL,
                reason=FailReason.AIR_SHIPPING_PROHIBITED,
                message=f"商品名に禁止キーワード: {keyword}"
            )

    return FilterResultDetail(
        result=FilterResult.PASS,
        message="空輸OK"
    )


def filter2_sls_size(product: Product, country: str = "TW") -> FilterResultDetail:
    """
    フィルタ2: SLSサイズ・重量制限（特に台湾）

    「小さくて軽い」＝「配送・破損・関税の事故率が低い」
    """
    if country not in SLS_LIMITS:
        return FilterResultDetail(
            result=FilterResult.WARN,
            message=f"国コード {country} の制限が未定義"
        )

    limit = SLS_LIMITS[country]

    # 重量チェック
    if product.weight_kg > limit.max_weight_kg:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.SIZE_WEIGHT_EXCEEDED,
            message=f"重量超過: {product.weight_kg}kg > {limit.max_weight_kg}kg"
        )

    # 各辺チェック
    if product.length_cm > limit.max_length_cm:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.SIZE_WEIGHT_EXCEEDED,
            message=f"長さ超過: {product.length_cm}cm > {limit.max_length_cm}cm"
        )

    if product.width_cm > limit.max_width_cm:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.SIZE_WEIGHT_EXCEEDED,
            message=f"幅超過: {product.width_cm}cm > {limit.max_width_cm}cm"
        )

    if product.height_cm > limit.max_height_cm:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.SIZE_WEIGHT_EXCEEDED,
            message=f"高さ超過: {product.height_cm}cm > {limit.max_height_cm}cm"
        )

    # 三辺合計チェック
    total = product.length_cm + product.width_cm + product.height_cm
    if total > limit.max_total_cm:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.SIZE_WEIGHT_EXCEEDED,
            message=f"三辺合計超過: {total}cm > {limit.max_total_cm}cm"
        )

    return FilterResultDetail(
        result=FilterResult.PASS,
        message=f"{limit.country}SLS制限内"
    )


def filter3_shipping_reliability(product: Product) -> FilterResultDetail:
    """
    フィルタ3: 仕入れ確実性（無在庫の生命線）

    無在庫の死因は「欠品」「遅延」「キャンセル」で、
    アカウント健全性に直撃する。
    """
    issues = []

    if not product.is_prime:
        issues.append("Prime非対応")

    if not product.is_fba:
        issues.append("FBA非対応")

    if product.shipping_days > 3:
        issues.append(f"出荷日数 {product.shipping_days}日 > 3日")

    if issues:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.SHIPPING_UNRELIABLE,
            message=", ".join(issues)
        )

    return FilterResultDetail(
        result=FilterResult.PASS,
        message="Prime/FBA/出荷OK"
    )


def filter4_profit(product: Product, config: ProfitConfig = None) -> FilterResultDetail:
    """
    フィルタ4: 利益確定性

    感覚で「儲かりそう」は禁止。

    販売価格 = (Amazon最安値×出品倍率＋固定費＋重量別固定費) / (1-手数料)
    利益額 = 販売価格×(1−手数料)−仕入価格−重量別固定費
    """
    if config is None:
        config = ProfitConfig()

    # 重量別固定費
    weight_cost = product.weight_kg * config.weight_cost_per_kg

    # 販売価格計算
    numerator = (product.price_jpy * config.markup_rate) + config.fixed_cost_jpy + weight_cost
    sell_price = numerator / (1 - config.commission_rate)

    # 利益計算
    profit = (sell_price * (1 - config.commission_rate)) - product.price_jpy - weight_cost

    if profit <= 0:
        return FilterResultDetail(
            result=FilterResult.FAIL,
            reason=FailReason.PROFIT_NEGATIVE,
            message=f"利益マイナス: {profit:.0f}円",
            profit_jpy=profit
        )

    # 利益率チェック（最低10%推奨）
    profit_rate = profit / sell_price
    if profit_rate < 0.1:
        return FilterResultDetail(
            result=FilterResult.WARN,
            reason=None,
            message=f"利益率低: {profit_rate:.1%} (利益 {profit:.0f}円)",
            profit_jpy=profit
        )

    return FilterResultDetail(
        result=FilterResult.PASS,
        message=f"利益 {profit:.0f}円 ({profit_rate:.1%})",
        profit_jpy=profit
    )


def filter5_brand_risk(product: Product, high_risk_brands: list = None) -> FilterResultDetail:
    """
    フィルタ5: 権利リスク（商標・ブランド）

    Shopeeは出品禁止や権利侵害に厳しく、ミスるとアカウント停止。
    初動は「無名〜汎用品」寄り。
    """
    if high_risk_brands is None:
        high_risk_brands = [
            "Nintendo", "Sony", "Disney", "Apple", "Samsung",
            "Nike", "Adidas", "Louis Vuitton", "Gucci", "Chanel",
            "任天堂", "ソニー", "ディズニー", "アップル",
        ]

    if product.brand:
        for risk_brand in high_risk_brands:
            if risk_brand.lower() in product.brand.lower():
                return FilterResultDetail(
                    result=FilterResult.FAIL,
                    reason=FailReason.BRAND_RISK,
                    message=f"高リスクブランド: {product.brand}"
                )

    # 商品名にもブランド名が含まれていないかチェック
    for risk_brand in high_risk_brands:
        if risk_brand.lower() in product.name.lower():
            return FilterResultDetail(
                result=FilterResult.WARN,
                reason=FailReason.BRAND_RISK,
                message=f"商品名にブランド名検出: {risk_brand}"
            )

    return FilterResultDetail(
        result=FilterResult.PASS,
        message="権利リスク低"
    )


def run_all_filters(product: Product, country: str = "TW", profit_config: ProfitConfig = None) -> dict:
    """
    全フィルタを実行して結果をまとめる

    選定手順:
    1. Amazonで候補を見つける
    2. フィルタ1（空輸NG）で落とす
    3. フィルタ2（小型軽量／台湾SLS）で落とす
    4. フィルタ3（Prime/FBA/出荷早い）で残す
    5. NONSTOの計算式で利益が残るものだけ採用
    6. 権利・商標で怪しいものは捨てる
    """
    results = {
        "product": product,
        "country": country,
        "filters": {},
        "final_result": FilterResult.PASS,
        "fail_reasons": [],
        "warnings": [],
    }

    # フィルタ1: 空輸NG
    r1 = filter1_air_shipping(product)
    results["filters"]["air_shipping"] = r1

    # フィルタ2: SLSサイズ
    r2 = filter2_sls_size(product, country)
    results["filters"]["sls_size"] = r2

    # フィルタ3: 仕入れ確実性
    r3 = filter3_shipping_reliability(product)
    results["filters"]["shipping"] = r3

    # フィルタ4: 利益
    r4 = filter4_profit(product, profit_config)
    results["filters"]["profit"] = r4

    # フィルタ5: 権利リスク
    r5 = filter5_brand_risk(product)
    results["filters"]["brand_risk"] = r5

    # 結果集計
    for name, result in results["filters"].items():
        if result.result == FilterResult.FAIL:
            results["final_result"] = FilterResult.FAIL
            results["fail_reasons"].append(f"{name}: {result.message}")
        elif result.result == FilterResult.WARN:
            results["warnings"].append(f"{name}: {result.message}")

    return results


def print_filter_result(results: dict) -> None:
    """フィルタ結果を表示"""
    product = results["product"]

    print(f"\n{'='*60}")
    print(f"商品: {product.name}")
    print(f"ASIN: {product.asin}")
    print(f"対象国: {results['country']}")
    print(f"{'='*60}")

    for name, result in results["filters"].items():
        status = "✓" if result.result == FilterResult.PASS else "✗" if result.result == FilterResult.FAIL else "⚠"
        print(f"  {status} {name}: {result.message}")

    print(f"{'='*60}")

    if results["final_result"] == FilterResult.PASS:
        profit = results["filters"]["profit"].profit_jpy
        print(f"結果: ✓ 採用可 (予想利益: {profit:.0f}円)")
    else:
        print(f"結果: ✗ 除外")
        for reason in results["fail_reasons"]:
            print(f"  - {reason}")

    if results["warnings"]:
        print("警告:")
        for warning in results["warnings"]:
            print(f"  ⚠ {warning}")


# 使用例
if __name__ == "__main__":
    # サンプル商品（台湾複製チェック用）
    sample_product = Product(
        asin="B08XXXXXX",
        name="シリコン製キッチンツールセット",
        price_jpy=1500,
        weight_kg=0.3,
        length_cm=20,
        width_cm=15,
        height_cm=5,
        is_prime=True,
        is_fba=True,
        shipping_days=2,
        category="kitchen_tools",
        brand=None,
        keywords=["シリコン", "キッチン", "調理器具"],
    )

    # 台湾向けフィルタ実行
    results = run_all_filters(sample_product, country="TW")
    print_filter_result(results)

    # NGサンプル（電池内蔵品）
    ng_product = Product(
        asin="B08YYYYYY",
        name="ワイヤレスイヤホン Bluetoothイヤホン",
        price_jpy=3000,
        weight_kg=0.1,
        length_cm=10,
        width_cm=8,
        height_cm=4,
        is_prime=True,
        is_fba=True,
        shipping_days=1,
        category="battery_internal",
        brand=None,
        keywords=["Bluetooth", "ワイヤレス", "充電"],
    )

    results_ng = run_all_filters(ng_product, country="TW")
    print_filter_result(results_ng)
