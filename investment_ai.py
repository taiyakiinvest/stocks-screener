"""
Investment AI - 投資分析AIシステム
東京証券取引所の銘柄を多角的に分析し、投資推奨を行うAIエンジン
"""

import pandas as pd
import yfinance as yf
import datetime as dt
import time
import json
from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any
from enum import Enum


# ================== 設定 ==================

class InvestmentStyle(Enum):
    """投資スタイル"""
    VALUE = "value"           # バリュー投資
    GROWTH = "growth"         # グロース投資
    DIVIDEND = "dividend"     # 配当重視
    BALANCED = "balanced"     # バランス型


# 指標の重み付け（投資スタイル別）
STYLE_WEIGHTS = {
    InvestmentStyle.VALUE: {
        "per": 0.25, "pbr": 0.20, "netcash_ratio": 0.20,
        "roe": 0.10, "dividend_yield": 0.10, "profit_margin": 0.10,
        "debt_ratio": 0.05
    },
    InvestmentStyle.GROWTH: {
        "per": 0.10, "pbr": 0.10, "netcash_ratio": 0.10,
        "roe": 0.25, "dividend_yield": 0.05, "profit_margin": 0.20,
        "revenue_growth": 0.15, "debt_ratio": 0.05
    },
    InvestmentStyle.DIVIDEND: {
        "per": 0.15, "pbr": 0.10, "netcash_ratio": 0.15,
        "roe": 0.10, "dividend_yield": 0.30, "profit_margin": 0.10,
        "debt_ratio": 0.10
    },
    InvestmentStyle.BALANCED: {
        "per": 0.15, "pbr": 0.15, "netcash_ratio": 0.15,
        "roe": 0.15, "dividend_yield": 0.15, "profit_margin": 0.15,
        "debt_ratio": 0.10
    }
}


# ================== データクラス ==================

@dataclass
class FinancialMetrics:
    """財務指標データ"""
    ticker: str
    name: str
    sector: str
    market_cap: float

    # バリュエーション
    per: Optional[float] = None           # 株価収益率
    pbr: Optional[float] = None           # 株価純資産倍率
    psr: Optional[float] = None           # 株価売上高倍率

    # 収益性
    roe: Optional[float] = None           # 自己資本利益率
    roa: Optional[float] = None           # 総資産利益率
    profit_margin: Optional[float] = None # 営業利益率

    # 財務健全性
    netcash_ratio: Optional[float] = None # ネットキャッシュ比率
    debt_ratio: Optional[float] = None    # 負債比率
    current_ratio: Optional[float] = None # 流動比率

    # 配当
    dividend_yield: Optional[float] = None  # 配当利回り
    payout_ratio: Optional[float] = None    # 配当性向

    # 成長性
    revenue_growth: Optional[float] = None  # 売上成長率
    earnings_growth: Optional[float] = None # 利益成長率

    # 価格情報
    current_price: Optional[float] = None
    fifty_two_week_high: Optional[float] = None
    fifty_two_week_low: Optional[float] = None


@dataclass
class InvestmentScore:
    """投資スコア"""
    ticker: str
    total_score: float          # 総合スコア (0-100)
    recommendation: str         # 推奨度
    confidence: float           # 信頼度 (0-1)

    # 各カテゴリスコア
    valuation_score: float      # バリュエーションスコア
    profitability_score: float  # 収益性スコア
    financial_health_score: float  # 財務健全性スコア
    dividend_score: float       # 配当スコア

    # 分析コメント
    strengths: List[str]        # 強み
    weaknesses: List[str]       # 弱み
    risks: List[str]            # リスク要因


@dataclass
class InvestmentReport:
    """投資レポート"""
    generated_at: str
    style: str
    total_analyzed: int
    top_picks: List[Dict[str, Any]]
    summary: str


# ================== AIエンジン ==================

class InvestmentAI:
    """投資分析AIエンジン"""

    def __init__(self, style: InvestmentStyle = InvestmentStyle.BALANCED):
        self.style = style
        self.weights = STYLE_WEIGHTS[style]

    def _safe_get_info(self, ticker: str) -> Optional[Dict]:
        """安全にティッカー情報を取得"""
        for attempt in range(3):
            try:
                info = yf.Ticker(ticker).info
                if info and info.get('regularMarketPrice'):
                    return info
            except Exception as e:
                if "rate limit" in str(e).lower() or "too many" in str(e).lower():
                    time.sleep(3 * (attempt + 1))
                else:
                    break
        return None

    def _safe_float(self, value: Any) -> Optional[float]:
        """安全にfloatに変換"""
        if value is None:
            return None
        try:
            result = float(value)
            return result if not (result != result) else None  # NaN check
        except (TypeError, ValueError):
            return None

    def extract_metrics(self, ticker: str) -> Optional[FinancialMetrics]:
        """財務指標を抽出"""
        info = self._safe_get_info(ticker)
        if not info:
            return None

        market_cap = self._safe_float(info.get('marketCap'))
        if not market_cap:
            return None

        total_cash = self._safe_float(info.get('totalCash')) or 0
        total_debt = self._safe_float(info.get('totalDebt')) or 0
        netcash_ratio = (total_cash - total_debt) / market_cap if market_cap > 0 else None

        total_assets = self._safe_float(info.get('totalAssets'))
        debt_ratio = (total_debt / total_assets * 100) if total_assets and total_assets > 0 else None

        return FinancialMetrics(
            ticker=ticker,
            name=info.get('shortName', info.get('longName', ticker)),
            sector=info.get('sector', '不明'),
            market_cap=market_cap,

            per=self._safe_float(info.get('trailingPE')),
            pbr=self._safe_float(info.get('priceToBook')),
            psr=self._safe_float(info.get('priceToSalesTrailing12Months')),

            roe=self._safe_float(info.get('returnOnEquity')),
            roa=self._safe_float(info.get('returnOnAssets')),
            profit_margin=self._safe_float(info.get('profitMargins')),

            netcash_ratio=netcash_ratio,
            debt_ratio=debt_ratio,
            current_ratio=self._safe_float(info.get('currentRatio')),

            dividend_yield=self._safe_float(info.get('dividendYield')),
            payout_ratio=self._safe_float(info.get('payoutRatio')),

            revenue_growth=self._safe_float(info.get('revenueGrowth')),
            earnings_growth=self._safe_float(info.get('earningsGrowth')),

            current_price=self._safe_float(info.get('currentPrice', info.get('regularMarketPrice'))),
            fifty_two_week_high=self._safe_float(info.get('fiftyTwoWeekHigh')),
            fifty_two_week_low=self._safe_float(info.get('fiftyTwoWeekLow')),
        )

    def _score_metric(self, value: Optional[float], optimal_range: tuple,
                      reverse: bool = False, max_score: float = 100) -> float:
        """指標をスコア化 (0-100)"""
        if value is None:
            return 50  # データなしは中央値

        low, high = optimal_range

        if reverse:  # 低いほど良い指標（PER, PBRなど）
            if value <= low:
                return max_score
            elif value >= high:
                return 0
            else:
                return max_score * (1 - (value - low) / (high - low))
        else:  # 高いほど良い指標（ROE, 配当利回りなど）
            if value >= high:
                return max_score
            elif value <= low:
                return 0
            else:
                return max_score * ((value - low) / (high - low))

    def calculate_score(self, metrics: FinancialMetrics) -> InvestmentScore:
        """投資スコアを計算"""

        # 各指標のスコア計算
        per_score = self._score_metric(metrics.per, (5, 30), reverse=True)
        pbr_score = self._score_metric(metrics.pbr, (0.5, 3), reverse=True)
        netcash_score = self._score_metric(metrics.netcash_ratio, (-0.5, 1.5), reverse=False)

        roe_score = self._score_metric(
            metrics.roe * 100 if metrics.roe else None, (5, 20), reverse=False
        )
        profit_margin_score = self._score_metric(
            metrics.profit_margin * 100 if metrics.profit_margin else None, (5, 20), reverse=False
        )

        debt_ratio_score = self._score_metric(metrics.debt_ratio, (0, 60), reverse=True)

        dividend_score = self._score_metric(
            metrics.dividend_yield * 100 if metrics.dividend_yield else None, (1, 5), reverse=False
        )

        revenue_growth_score = self._score_metric(
            metrics.revenue_growth * 100 if metrics.revenue_growth else None, (-5, 20), reverse=False
        )

        # カテゴリ別スコア
        valuation_score = (per_score * 0.5 + pbr_score * 0.5)
        profitability_score = (roe_score * 0.6 + profit_margin_score * 0.4)
        financial_health_score = (netcash_score * 0.6 + debt_ratio_score * 0.4)
        dividend_score_cat = dividend_score

        # 重み付け総合スコア
        scores = {
            "per": per_score,
            "pbr": pbr_score,
            "netcash_ratio": netcash_score,
            "roe": roe_score,
            "dividend_yield": dividend_score,
            "profit_margin": profit_margin_score,
            "debt_ratio": debt_ratio_score,
            "revenue_growth": revenue_growth_score
        }

        total_score = sum(
            scores.get(key, 50) * weight
            for key, weight in self.weights.items()
        )

        # 信頼度（データの充実度）
        available_metrics = sum(1 for v in [
            metrics.per, metrics.pbr, metrics.roe,
            metrics.profit_margin, metrics.netcash_ratio,
            metrics.dividend_yield, metrics.debt_ratio
        ] if v is not None)
        confidence = available_metrics / 7

        # 強み・弱み・リスク分析
        strengths, weaknesses, risks = self._analyze_factors(metrics, scores)

        # 推奨度
        recommendation = self._get_recommendation(total_score, confidence)

        return InvestmentScore(
            ticker=metrics.ticker,
            total_score=round(total_score, 1),
            recommendation=recommendation,
            confidence=round(confidence, 2),
            valuation_score=round(valuation_score, 1),
            profitability_score=round(profitability_score, 1),
            financial_health_score=round(financial_health_score, 1),
            dividend_score=round(dividend_score_cat, 1),
            strengths=strengths,
            weaknesses=weaknesses,
            risks=risks
        )

    def _analyze_factors(self, metrics: FinancialMetrics,
                         scores: Dict[str, float]) -> tuple:
        """強み・弱み・リスク要因を分析"""
        strengths = []
        weaknesses = []
        risks = []

        # PER分析
        if metrics.per is not None:
            if metrics.per <= 10:
                strengths.append(f"割安なPER ({metrics.per:.1f}倍)")
            elif metrics.per > 25:
                weaknesses.append(f"割高なPER ({metrics.per:.1f}倍)")

        # PBR分析
        if metrics.pbr is not None:
            if metrics.pbr <= 1:
                strengths.append(f"純資産以下の評価 (PBR {metrics.pbr:.2f}倍)")
            elif metrics.pbr > 3:
                weaknesses.append(f"高めのPBR ({metrics.pbr:.2f}倍)")

        # ROE分析
        if metrics.roe is not None:
            roe_pct = metrics.roe * 100
            if roe_pct >= 15:
                strengths.append(f"高い収益効率 (ROE {roe_pct:.1f}%)")
            elif roe_pct < 5:
                weaknesses.append(f"低い収益効率 (ROE {roe_pct:.1f}%)")

        # ネットキャッシュ比率
        if metrics.netcash_ratio is not None:
            if metrics.netcash_ratio >= 1:
                strengths.append(f"潤沢な現金 (ネットキャッシュ比率 {metrics.netcash_ratio:.2f})")
            elif metrics.netcash_ratio < 0:
                risks.append("純負債状態")

        # 配当利回り
        if metrics.dividend_yield is not None:
            div_pct = metrics.dividend_yield * 100
            if div_pct >= 3:
                strengths.append(f"魅力的な配当利回り ({div_pct:.2f}%)")
            elif div_pct < 1 and div_pct > 0:
                weaknesses.append(f"低い配当利回り ({div_pct:.2f}%)")

        # 負債比率
        if metrics.debt_ratio is not None:
            if metrics.debt_ratio > 50:
                risks.append(f"高い負債比率 ({metrics.debt_ratio:.1f}%)")

        # 時価総額によるリスク
        if metrics.market_cap < 10_000_000_000:  # 100億円未満
            risks.append("小型株リスク（流動性懸念）")

        # 52週高値/安値との比較
        if metrics.current_price and metrics.fifty_two_week_high:
            from_high = (metrics.current_price / metrics.fifty_two_week_high - 1) * 100
            if from_high < -30:
                strengths.append(f"52週高値から{abs(from_high):.0f}%下落（反発余地）")
                risks.append("株価下落トレンドの可能性")

        return strengths, weaknesses, risks

    def _get_recommendation(self, score: float, confidence: float) -> str:
        """スコアから推奨度を判定"""
        adjusted_score = score * (0.5 + confidence * 0.5)

        if adjusted_score >= 75:
            return "強く推奨"
        elif adjusted_score >= 60:
            return "推奨"
        elif adjusted_score >= 45:
            return "中立"
        elif adjusted_score >= 30:
            return "注意"
        else:
            return "非推奨"

    def analyze_ticker(self, ticker: str) -> Optional[Dict[str, Any]]:
        """単一銘柄を分析"""
        metrics = self.extract_metrics(ticker)
        if not metrics:
            return None

        score = self.calculate_score(metrics)

        return {
            "metrics": asdict(metrics),
            "score": asdict(score)
        }

    def analyze_portfolio(self, tickers: List[str],
                          progress_callback=None) -> List[Dict[str, Any]]:
        """複数銘柄を分析"""
        results = []
        total = len(tickers)

        for i, ticker in enumerate(tickers):
            if progress_callback:
                progress_callback(i + 1, total, ticker)

            result = self.analyze_ticker(ticker)
            if result:
                results.append(result)

            time.sleep(1)  # レート制限対策

        # スコア順にソート
        results.sort(key=lambda x: x['score']['total_score'], reverse=True)
        return results

    def generate_report(self, results: List[Dict[str, Any]],
                        top_n: int = 10) -> InvestmentReport:
        """投資レポートを生成"""

        top_picks = []
        for result in results[:top_n]:
            metrics = result['metrics']
            score = result['score']

            top_picks.append({
                "rank": len(top_picks) + 1,
                "ticker": metrics['ticker'],
                "name": metrics['name'],
                "sector": metrics['sector'],
                "total_score": score['total_score'],
                "recommendation": score['recommendation'],
                "per": metrics['per'],
                "pbr": metrics['pbr'],
                "dividend_yield": f"{metrics['dividend_yield']*100:.2f}%" if metrics['dividend_yield'] else "N/A",
                "strengths": score['strengths'][:3],
                "risks": score['risks'][:2]
            })

        # サマリー生成
        avg_score = sum(r['score']['total_score'] for r in results) / len(results) if results else 0
        strong_buys = sum(1 for r in results if r['score']['recommendation'] == "強く推奨")
        buys = sum(1 for r in results if r['score']['recommendation'] == "推奨")

        summary = f"""
分析完了: {len(results)}銘柄を{self.style.value}スタイルで評価

【市場概況】
- 平均スコア: {avg_score:.1f}点
- 強く推奨: {strong_buys}銘柄
- 推奨: {buys}銘柄

【投資判断】
{"市場に割安な銘柄が多く存在します。" if avg_score > 55 else "現在の市場は全体的に割高な傾向があります。"}
上位銘柄は財務健全性が高く、投資妙味があります。
"""

        return InvestmentReport(
            generated_at=dt.datetime.now().isoformat(),
            style=self.style.value,
            total_analyzed=len(results),
            top_picks=top_picks,
            summary=summary.strip()
        )

    def print_report(self, report: InvestmentReport):
        """レポートをコンソール出力"""
        print("=" * 60)
        print("  Investment AI - 投資分析レポート")
        print("=" * 60)
        print(f"\n生成日時: {report.generated_at}")
        print(f"投資スタイル: {report.style}")
        print(f"分析銘柄数: {report.total_analyzed}")
        print("\n" + report.summary)
        print("\n" + "-" * 60)
        print("  TOP PICKS - 推奨銘柄")
        print("-" * 60)

        for pick in report.top_picks:
            print(f"\n#{pick['rank']} {pick['ticker']} - {pick['name']}")
            print(f"   セクター: {pick['sector']}")
            print(f"   スコア: {pick['total_score']}点 【{pick['recommendation']}】")
            print(f"   PER: {pick['per']:.1f}倍" if pick['per'] else "   PER: N/A", end="")
            print(f" | PBR: {pick['pbr']:.2f}倍" if pick['pbr'] else " | PBR: N/A", end="")
            print(f" | 配当: {pick['dividend_yield']}")

            if pick['strengths']:
                print(f"   強み: {', '.join(pick['strengths'])}")
            if pick['risks']:
                print(f"   リスク: {', '.join(pick['risks'])}")

        print("\n" + "=" * 60)


# ================== メイン処理 ==================

def main():
    """メイン実行"""
    print("Investment AI を起動中...")

    # AIエンジン初期化（バランス型）
    ai = InvestmentAI(style=InvestmentStyle.BALANCED)

    # ティッカーリスト読み込み
    try:
        df = pd.read_csv("tickers.csv")
        tickers = df["ticker"].tolist()
    except FileNotFoundError:
        print("tickers.csv が見つかりません。サンプル銘柄で実行します。")
        tickers = [
            "7203.T",  # トヨタ
            "6758.T",  # ソニー
            "9984.T",  # ソフトバンクG
            "6861.T",  # キーエンス
            "8306.T",  # 三菱UFJ
        ]

    # 進捗表示コールバック
    def show_progress(current, total, ticker):
        print(f"\r分析中... [{current}/{total}] {ticker}          ", end="", flush=True)

    # 分析実行
    print(f"\n{len(tickers)}銘柄を分析します...\n")
    results = ai.analyze_portfolio(tickers, progress_callback=show_progress)
    print("\n")

    # レポート生成・出力
    report = ai.generate_report(results, top_n=10)
    ai.print_report(report)

    # JSON出力
    output_file = f"investment_report_{dt.date.today()}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(asdict(report), f, ensure_ascii=False, indent=2)
    print(f"\nレポートを {output_file} に保存しました。")


if __name__ == "__main__":
    main()
