"""
記憶喚起データベース
年代別の社会データで思い出を引き出す
"""

from typing import Dict, Optional


class HistoricalData:
    """年代データベースクラス"""

    # 年代別データ（1945-2020年）
    DATA = {
        1945: {
            "events": ["終戦", "広島・長崎原爆投下", "ポツダム宣言受諾"],
            "songs": ["リンゴの唄"],
            "prices": {"ラーメン": "5円", "コーヒー": "10円"},
            "culture": "戦後復興期の始まり、焼け跡からの再建"
        },
        1950: {
            "events": ["朝鮮戦争勃発", "警察予備隊発足"],
            "songs": ["青い山脈", "長崎の鐘"],
            "prices": {"ラーメン": "15円", "コーヒー": "30円"},
            "culture": "復興需要、特需景気"
        },
        1955: {
            "events": ["自由民主党結成", "森永ヒ素ミルク事件"],
            "songs": ["おさななじみ", "リンゴ追分"],
            "prices": {"ラーメン": "30円", "コーヒー": "50円"},
            "culture": "もはや戦後ではない、高度経済成長の兆し"
        },
        1960: {
            "events": ["安保闘争", "池田内閣所得倍増計画", "カラーテレビ放送開始"],
            "songs": ["誰よりも君を愛す", "潮来笠"],
            "prices": {"ラーメン": "40円", "コーヒー": "60円"},
            "culture": "高度経済成長期、三種の神器（テレビ・洗濯機・冷蔵庫）"
        },
        1964: {
            "events": ["東京オリンピック", "東海道新幹線開業", "海外旅行自由化"],
            "songs": ["こんにちは赤ちゃん", "東京五輪音頭"],
            "prices": {"ラーメン": "50円", "コーヒー": "80円"},
            "culture": "オリンピック景気、新幹線時代の幕開け"
        },
        1965: {
            "events": ["日韓基本条約締結", "朝永振一郎ノーベル賞"],
            "songs": ["柔", "君といつまでも"],
            "prices": {"ラーメン": "60円", "コーヒー": "90円"},
            "culture": "高度成長の最盛期、いざなぎ景気"
        },
        1970: {
            "events": ["大阪万博", "よど号ハイジャック事件", "三島由紀夫事件"],
            "songs": ["黒ネコのタンゴ", "知床旅情"],
            "prices": {"ラーメン": "100円", "コーヒー": "150円"},
            "culture": "万博ブーム、3C（カー・クーラー・カラーテレビ）"
        },
        1975: {
            "events": ["ベトナム戦争終結", "沖縄海洋博", "昭和天皇訪米"],
            "songs": ["北の宿から", "シクラメンのかほり"],
            "prices": {"ラーメン": "200円", "コーヒー": "250円"},
            "culture": "オイルショック後の安定成長期"
        },
        1980: {
            "events": ["モスクワオリンピック（日本不参加）", "イラン・イラク戦争"],
            "songs": ["もしもピアノが弾けたなら", "関白宣言"],
            "prices": {"ラーメン": "300円", "コーヒー": "350円"},
            "culture": "第二次オイルショック、家庭用ゲーム機普及"
        },
        1985: {
            "events": ["日航機墜落事故", "プラザ合意", "つくば万博"],
            "songs": ["ミ・アモーレ", "恋におちて"],
            "prices": {"ラーメン": "400円", "コーヒー": "400円"},
            "culture": "バブル経済の始まり、円高不況"
        },
        1990: {
            "events": ["湾岸戦争", "バブル崩壊", "東西ドイツ統一"],
            "songs": ["おどるポンポコリン", "浪漫飛行"],
            "prices": {"ラーメン": "500円", "コーヒー": "450円"},
            "culture": "バブル経済の終焉"
        },
        1995: {
            "events": ["阪神淡路大震災", "地下鉄サリン事件", "Windows95発売"],
            "songs": ["LOVE LOVE LOVE", "WOW WAR TONIGHT"],
            "prices": {"ラーメン": "600円", "コーヒー": "500円"},
            "culture": "IT革命の始まり、失われた10年"
        },
        2000: {
            "events": ["シドニーオリンピック", "ITバブル崩壊", "2000年問題"],
            "songs": ["TSUNAMI", "桜坂"],
            "prices": {"ラーメン": "650円", "コーヒー": "500円"},
            "culture": "インターネット普及期、携帯電話の普及"
        },
        2005: {
            "events": ["愛知万博", "JR福知山線脱線事故", "郵政民営化"],
            "songs": ["青春アミーゴ", "花"],
            "prices": {"ラーメン": "700円", "コーヒー": "500円"},
            "culture": "デジタル化の進展、格差社会"
        },
        2010: {
            "events": ["はやぶさ帰還", "尖閣諸島問題", "スマートフォン普及"],
            "songs": ["Beginner", "ヘビーローテーション"],
            "prices": {"ラーメン": "750円", "コーヒー": "500円"},
            "culture": "SNS時代、スマートフォン革命"
        },
        2015: {
            "events": ["マイナンバー制度開始", "北陸新幹線開業"],
            "songs": ["R.Y.U.S.E.I.", "ラブラドール・レトリバー"],
            "prices": {"ラーメン": "800円", "コーヒー": "500円"},
            "culture": "訪日観光ブーム、IoT・AI時代の幕開け"
        },
        2020: {
            "events": ["新型コロナウイルス世界的流行", "東京オリンピック延期"],
            "songs": ["紅蓮華", "香水"],
            "prices": {"ラーメン": "850円", "コーヒー": "500円"},
            "culture": "コロナ禍、リモートワーク、デジタル化加速"
        }
    }

    @classmethod
    def get_data_for_year(cls, year: int) -> Optional[Dict]:
        """
        指定年のデータを取得（最も近い年代のデータを返す）

        Args:
            year: 年

        Returns:
            年代データ
        """
        # 完全一致
        if year in cls.DATA:
            return cls.DATA[year]

        # 最も近い年を探す
        years = sorted(cls.DATA.keys())
        closest_year = min(years, key=lambda y: abs(y - year))

        return cls.DATA[closest_year]

    @classmethod
    def get_context_for_age(cls, birth_year: int, age: int) -> str:
        """
        年齢に応じたコンテキストを生成

        Args:
            birth_year: 生年
            age: 年齢

        Returns:
            コンテキスト文字列
        """
        target_year = birth_year + age
        data = cls.get_data_for_year(target_year)

        if not data:
            return ""

        context = f"\n【{target_year}年頃、{age}歳の頃】\n"

        # 重大事件
        if data.get("events"):
            events = "、".join(data["events"][:2])  # 最大2つ
            context += f"この年は{events}がありました。\n"

        # 流行歌
        if data.get("songs"):
            songs = "、".join(data["songs"][:2])  # 最大2つ
            context += f"「{songs}」などが流行っていましたね。\n"

        # 物価
        if data.get("prices"):
            prices = data["prices"]
            price_str = "、".join([f"{k}が{v}" for k, v in prices.items()])
            context += f"当時は{price_str}くらいでした。\n"

        # 時代背景
        if data.get("culture"):
            context += f"{data['culture']}の時代でしたね。\n"

        return context

    @classmethod
    def get_era_summary(cls, birth_year: int, start_age: int, end_age: int) -> str:
        """
        時代背景のまとめを取得

        Args:
            birth_year: 生年
            start_age: 開始年齢
            end_age: 終了年齢

        Returns:
            時代背景のまとめ
        """
        summaries = []

        for age in range(start_age, end_age + 1, 5):
            year = birth_year + age
            data = cls.get_data_for_year(year)

            if data:
                summary = f"{year}年（{age}歳頃）: {data.get('culture', '')}"
                summaries.append(summary)

        return "\n".join(summaries)

    @classmethod
    def get_all_years(cls) -> list:
        """
        全年代のリストを取得

        Returns:
            年代のリスト
        """
        return sorted(cls.DATA.keys())
