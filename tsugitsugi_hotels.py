"""
TsugiTsugi（ツギツギ）対象ホテル一覧とランキング

東急株式会社が提供する定額制宿泊サービス「TsugiTsugi」の対象ホテルを
グレード別・エリア別に整理したデータ

データソース: 公式サイト、プレスリリース、各種メディア (2024-2025年)
対象施設数: 約400施設以上（随時追加）
"""

# ホテルグレード定義
HOTEL_GRADES = {
    "S": "プレミアム（高級リゾート・フルサービス）",
    "A": "ハイグレード（エクセルホテル・中級）",
    "B": "スタンダード（REIホテル・ステイ）",
    "C": "エコノミー（提携ビジネスホテル）",
}

# TsugiTsugi対象ホテル一覧（グレード・エリア別）
TSUGITSUGI_HOTELS = {
    # ============================================
    # Sランク: プレミアム（高級リゾート・フルサービス）
    # ============================================
    "S": {
        "description": "高級リゾートホテル・フルサービスホテル",
        "hotels": [
            # 東京
            {"name": "ザ・キャピトルホテル東急", "area": "東京", "prefecture": "東京都", "type": "シティ"},
            {"name": "セルリアンタワー東急ホテル", "area": "東京", "prefecture": "東京都", "type": "シティ"},

            # 北海道
            {"name": "ザ・ウィンザーホテル洞爺リゾート＆スパ", "area": "北海道", "prefecture": "北海道", "type": "リゾート"},
            {"name": "サフィールホテル稚内", "area": "北海道", "prefecture": "北海道", "type": "リゾート"},
            {"name": "ニセコノーザンリゾート・アンヌプリ", "area": "北海道", "prefecture": "北海道", "type": "リゾート"},

            # 長野・中部
            {"name": "蓼科東急ホテル", "area": "長野", "prefecture": "長野県", "type": "リゾート"},
            {"name": "白馬東急ホテル", "area": "長野", "prefecture": "長野県", "type": "リゾート"},
            {"name": "軽井沢倶楽部 ホテル軽井沢1130／ヒューイットリゾート", "area": "長野", "prefecture": "長野県", "type": "リゾート"},
            {"name": "緑翠亭 景水", "area": "長野", "prefecture": "長野県", "type": "温泉旅館"},

            # 伊豆・静岡
            {"name": "下田東急ホテル", "area": "伊豆", "prefecture": "静岡県", "type": "リゾート"},
            {"name": "伊豆今井浜東急ホテル", "area": "伊豆", "prefecture": "静岡県", "type": "リゾート"},

            # 沖縄
            {"name": "宮古島東急ホテル＆リゾーツ", "area": "沖縄", "prefecture": "沖縄県", "type": "リゾート"},
            {"name": "アラマハイナ コンドホテル", "area": "沖縄", "prefecture": "沖縄県", "type": "リゾート"},
            {"name": "ホテルマハイナ ウェルネスリゾートオキナワ", "area": "沖縄", "prefecture": "沖縄県", "type": "リゾート"},
            {"name": "ホテルアラクージュ オキナワ", "area": "沖縄", "prefecture": "沖縄県", "type": "リゾート"},
            {"name": "ロイヤルビューホテル美ら海", "area": "沖縄", "prefecture": "沖縄県", "type": "リゾート"},

            # 九州
            {"name": "阿蘇キャニオンテラス＆ロッジ", "area": "九州", "prefecture": "熊本県", "type": "リゾート"},
            {"name": "HILLTOP RESORT FUKUOKA", "area": "九州", "prefecture": "福岡県", "type": "リゾート"},

            # 東北
            {"name": "ANAクラウンプラザリゾート安比高原", "area": "東北", "prefecture": "岩手県", "type": "リゾート"},

            # 東急バケーションズ
            {"name": "東急バケーションズ 蓼科", "area": "長野", "prefecture": "長野県", "type": "リゾート"},
            {"name": "東急バケーションズ 伊豆", "area": "伊豆", "prefecture": "静岡県", "type": "リゾート"},
            {"name": "東急バケーションズ 箱根", "area": "箱根", "prefecture": "神奈川県", "type": "リゾート"},
            {"name": "東急バケーションズ 札幌", "area": "北海道", "prefecture": "北海道", "type": "リゾート"},
        ]
    },

    # ============================================
    # Aランク: ハイグレード（エクセルホテル系）
    # ============================================
    "A": {
        "description": "エクセルホテル・グランドメルキュール等の中上級ホテル",
        "hotels": [
            # 東京・関東
            {"name": "渋谷エクセルホテル東急", "area": "東京", "prefecture": "東京都", "type": "シティ"},
            {"name": "二子玉川エクセルホテル東急", "area": "東京", "prefecture": "東京都", "type": "シティ"},
            {"name": "吉祥寺エクセルホテル東急", "area": "東京", "prefecture": "東京都", "type": "シティ"},
            {"name": "羽田エクセルホテル東急", "area": "東京", "prefecture": "東京都", "type": "シティ"},
            {"name": "札幌エクセルホテル東急", "area": "北海道", "prefecture": "北海道", "type": "シティ"},
            {"name": "博多エクセルホテル東急", "area": "九州", "prefecture": "福岡県", "type": "シティ"},
            {"name": "大阪エクセルホテル東急", "area": "大阪", "prefecture": "大阪府", "type": "シティ"},
            {"name": "松江エクセルホテル東急", "area": "中国", "prefecture": "島根県", "type": "シティ"},
            {"name": "富山エクセルホテル東急", "area": "北陸", "prefecture": "富山県", "type": "シティ"},

            # グランドメルキュール（アコー提携）
            {"name": "グランドメルキュール札幌大通公園", "area": "北海道", "prefecture": "北海道", "type": "シティ"},
            {"name": "グランドメルキュール東京銀座", "area": "東京", "prefecture": "東京都", "type": "シティ"},
            {"name": "グランドメルキュール京都", "area": "京都", "prefecture": "京都府", "type": "シティ"},
            {"name": "グランドメルキュール沖縄残波岬リゾート", "area": "沖縄", "prefecture": "沖縄県", "type": "リゾート"},

            # その他ハイグレード
            {"name": "金沢東急ホテル", "area": "北陸", "prefecture": "石川県", "type": "シティ"},
            {"name": "名古屋東急ホテル", "area": "中部", "prefecture": "愛知県", "type": "シティ"},
            {"name": "京都東急ホテル", "area": "京都", "prefecture": "京都府", "type": "シティ"},
            {"name": "富士山三島東急ホテル", "area": "静岡", "prefecture": "静岡県", "type": "シティ"},
            {"name": "SAPPORO STREAM HOTEL", "area": "北海道", "prefecture": "北海道", "type": "シティ"},
            {"name": "渋谷ストリームエクセルホテル東急", "area": "東京", "prefecture": "東京都", "type": "シティ"},

            # クインテッサホテル（コアグローバルマネジメント提携）
            {"name": "クインテッサホテル札幌", "area": "北海道", "prefecture": "北海道", "type": "シティ"},
            {"name": "クインテッサホテル札幌すすきの", "area": "北海道", "prefecture": "北海道", "type": "シティ"},
            {"name": "クインテッサホテル札幌すすきの63 Relax＆Spa", "area": "北海道", "prefecture": "北海道", "type": "シティ"},
            {"name": "クインテッサホテル東京銀座", "area": "東京", "prefecture": "東京都", "type": "シティ"},
            {"name": "クインテッサホテル大阪心斎橋 Comic&Books", "area": "大阪", "prefecture": "大阪府", "type": "シティ"},
            {"name": "クインテッサホテル大阪ベイ", "area": "大阪", "prefecture": "大阪府", "type": "シティ"},
            {"name": "クインテッサホテル伊勢志摩 かなたのさと", "area": "三重", "prefecture": "三重県", "type": "リゾート"},
        ]
    },

    # ============================================
    # Bランク: スタンダード（REIホテル・ステイ系）
    # ============================================
    "B": {
        "description": "東急REIホテル・東急ステイ等のビジネスホテル",
        "hotels": [
            # 東急REIホテル
            {"name": "札幌東急REIホテル", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "渋谷東急REIホテル", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "吉祥寺東急REIホテル", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "川崎キングスカイフロント東急REIホテル", "area": "神奈川", "prefecture": "神奈川県", "type": "ビジネス"},
            {"name": "横浜東急REIホテル", "area": "神奈川", "prefecture": "神奈川県", "type": "ビジネス"},
            {"name": "長野東急REIホテル", "area": "長野", "prefecture": "長野県", "type": "ビジネス"},
            {"name": "大阪東急REIホテル", "area": "大阪", "prefecture": "大阪府", "type": "ビジネス"},
            {"name": "新大阪江坂東急REIホテル", "area": "大阪", "prefecture": "大阪府", "type": "ビジネス"},
            {"name": "神戸三宮東急REIホテル", "area": "兵庫", "prefecture": "兵庫県", "type": "ビジネス"},
            {"name": "神戸元町東急REIホテル", "area": "兵庫", "prefecture": "兵庫県", "type": "ビジネス"},
            {"name": "広島東急REIホテル", "area": "中国", "prefecture": "広島県", "type": "ビジネス"},
            {"name": "高松東急REIホテル", "area": "四国", "prefecture": "香川県", "type": "ビジネス"},
            {"name": "松山東急REIホテル", "area": "四国", "prefecture": "愛媛県", "type": "ビジネス"},
            {"name": "博多東急REIホテル", "area": "九州", "prefecture": "福岡県", "type": "ビジネス"},
            {"name": "熊本東急REIホテル", "area": "九州", "prefecture": "熊本県", "type": "ビジネス"},
            {"name": "那覇東急REIホテル", "area": "沖縄", "prefecture": "沖縄県", "type": "ビジネス"},

            # 東急ステイ
            {"name": "東急ステイ銀座", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "東急ステイ新宿", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "東急ステイ渋谷", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "東急ステイ池袋", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "東急ステイ五反田", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "東急ステイ四谷", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "東急ステイ札幌", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "東急ステイ札幌大通", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "東急ステイ函館朝市 灯の湯", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "東急ステイ京都", "area": "京都", "prefecture": "京都府", "type": "ビジネス"},
            {"name": "東急ステイ大阪", "area": "大阪", "prefecture": "大阪府", "type": "ビジネス"},
            {"name": "東急ステイ博多", "area": "九州", "prefecture": "福岡県", "type": "ビジネス"},

            # メルキュール（アコー提携）
            {"name": "メルキュール東京銀座", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "メルキュール大阪難波", "area": "大阪", "prefecture": "大阪府", "type": "ビジネス"},
            {"name": "メルキュール京都ステーション", "area": "京都", "prefecture": "京都府", "type": "ビジネス"},
            {"name": "メルキュール沖縄那覇", "area": "沖縄", "prefecture": "沖縄県", "type": "ビジネス"},
            {"name": "メルキュール札幌", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "メルキュール横須賀", "area": "神奈川", "prefecture": "神奈川県", "type": "ビジネス"},

            # アーバンホテル（提携）
            {"name": "アーバンホテル京都二条プレミアム", "area": "京都", "prefecture": "京都府", "type": "ビジネス"},
            {"name": "アーバンホテル京都四条プレミアム", "area": "京都", "prefecture": "京都府", "type": "ビジネス"},
            {"name": "アーバンホテル京都五条プレミアム", "area": "京都", "prefecture": "京都府", "type": "ビジネス"},
        ]
    },

    # ============================================
    # Cランク: エコノミー（提携ビジネスホテル）
    # ============================================
    "C": {
        "description": "JRイン・からくさ等の提携ビジネスホテル",
        "hotels": [
            # JRイン
            {"name": "JRイン札幌", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "JRイン札幌駅南口", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "JRイン札幌北2条", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "JRイン千歳", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "JRイン函館", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "JRイン旭川", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "JRイン帯広", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},

            # からくさホテル
            {"name": "からくさホテル札幌", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "からくさホテル東京", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "からくさホテル大阪", "area": "大阪", "prefecture": "大阪府", "type": "ビジネス"},

            # ソラリア西鉄ホテル
            {"name": "ソラリア西鉄ホテル札幌", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "ソラリア西鉄ホル福岡", "area": "九州", "prefecture": "福岡県", "type": "ビジネス"},

            # フェアフィールド・バイ・マリオット
            {"name": "フェアフィールド・バイ・マリオット・北海道えにわ", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},
            {"name": "フェアフィールド・バイ・マリオット・北海道南富良野", "area": "北海道", "prefecture": "北海道", "type": "ビジネス"},

            # クインテッサホテル（Comic&Books系）
            {"name": "クインテッサホテル東京羽田 Comic&Books", "area": "東京", "prefecture": "東京都", "type": "ビジネス"},
            {"name": "クインテッサホテル千葉船橋", "area": "千葉", "prefecture": "千葉県", "type": "ビジネス"},
            {"name": "クインテッサホテル大垣", "area": "岐阜", "prefecture": "岐阜県", "type": "ビジネス"},
            {"name": "クインテッサホテル小倉 Comic&Books", "area": "九州", "prefecture": "福岡県", "type": "ビジネス"},
            {"name": "クインテッサホテル福岡天神南", "area": "九州", "prefecture": "福岡県", "type": "ビジネス"},
            {"name": "クインテッサホテル福岡天神 Comic&Books", "area": "九州", "prefecture": "福岡県", "type": "ビジネス"},
            {"name": "クインテッサホテル福岡博多 Relax＆Sleep", "area": "九州", "prefecture": "福岡県", "type": "ビジネス"},
            {"name": "クインテッサホテル佐世保", "area": "九州", "prefecture": "長崎県", "type": "ビジネス"},
            {"name": "クインテッサホテル鹿児島天文館 Relax＆Sleep", "area": "九州", "prefecture": "鹿児島県", "type": "ビジネス"},

            # エディスターホテル
            {"name": "ザ エディスターホテル成田", "area": "千葉", "prefecture": "千葉県", "type": "ビジネス"},
            {"name": "ザ エディスターホテル京都二条 Comic&Books", "area": "京都", "prefecture": "京都府", "type": "ビジネス"},

            # その他
            {"name": "函館湯の川温泉 海と灯／ヒューイットリゾート", "area": "北海道", "prefecture": "北海道", "type": "温泉"},
            {"name": "ホテルヒューイット甲子園", "area": "兵庫", "prefecture": "兵庫県", "type": "ビジネス"},
            {"name": "オーベルジュほまち 三國湊", "area": "福井", "prefecture": "福井県", "type": "旅館"},
            {"name": "ホテルゆがふいんおきなわ", "area": "沖縄", "prefecture": "沖縄県", "type": "ビジネス"},
            {"name": "館山リゾートホテル", "area": "千葉", "prefecture": "千葉県", "type": "リゾート"},
            {"name": "ウィスタリアンライフクラブ ヴェルデの森", "area": "静岡", "prefecture": "静岡県", "type": "リゾート"},
            {"name": "ホテルスプリングス幕張", "area": "千葉", "prefecture": "千葉県", "type": "ビジネス"},
            {"name": "ホテルプラザオーサカ", "area": "大阪", "prefecture": "大阪府", "type": "ビジネス"},
        ]
    }
}


def get_all_hotels():
    """全ホテル一覧を取得"""
    all_hotels = []
    for grade, data in TSUGITSUGI_HOTELS.items():
        for hotel in data["hotels"]:
            hotel_with_grade = hotel.copy()
            hotel_with_grade["grade"] = grade
            hotel_with_grade["grade_name"] = HOTEL_GRADES[grade]
            all_hotels.append(hotel_with_grade)
    return all_hotels


def get_hotels_by_grade(grade):
    """グレード別にホテルを取得"""
    if grade not in TSUGITSUGI_HOTELS:
        return []
    return TSUGITSUGI_HOTELS[grade]["hotels"]


def get_hotels_by_area(area):
    """エリア別にホテルを取得"""
    result = []
    for grade, data in TSUGITSUGI_HOTELS.items():
        for hotel in data["hotels"]:
            if hotel["area"] == area:
                hotel_with_grade = hotel.copy()
                hotel_with_grade["grade"] = grade
                result.append(hotel_with_grade)
    return result


def get_hotels_by_prefecture(prefecture):
    """都道府県別にホテルを取得"""
    result = []
    for grade, data in TSUGITSUGI_HOTELS.items():
        for hotel in data["hotels"]:
            if hotel["prefecture"] == prefecture:
                hotel_with_grade = hotel.copy()
                hotel_with_grade["grade"] = grade
                result.append(hotel_with_grade)
    return result


def print_hotel_summary():
    """ホテル一覧のサマリーを表示"""
    print("=" * 60)
    print("TsugiTsugi（ツギツギ）対象ホテル一覧")
    print("=" * 60)
    print()

    total = 0
    for grade in ["S", "A", "B", "C"]:
        data = TSUGITSUGI_HOTELS[grade]
        count = len(data["hotels"])
        total += count
        print(f"【{grade}ランク】{HOTEL_GRADES[grade]}")
        print(f"  施設数: {count}件")
        print()

    print(f"合計: {total}件（※これはサンプルデータです。実際は400施設以上）")
    print()
    print("※最新の対象施設は公式サイト（https://tsugitsugi.com/）をご確認ください")


def print_hotels_by_grade():
    """グレード別にホテルを表示"""
    for grade in ["S", "A", "B", "C"]:
        data = TSUGITSUGI_HOTELS[grade]
        print()
        print("=" * 60)
        print(f"【{grade}ランク】{HOTEL_GRADES[grade]}")
        print("=" * 60)

        # エリア別にグループ化
        by_area = {}
        for hotel in data["hotels"]:
            area = hotel["area"]
            if area not in by_area:
                by_area[area] = []
            by_area[area].append(hotel)

        for area, hotels in sorted(by_area.items()):
            print(f"\n■ {area}")
            for hotel in hotels:
                print(f"  - {hotel['name']} ({hotel['type']})")


if __name__ == "__main__":
    print_hotel_summary()
    print()
    print_hotels_by_grade()
