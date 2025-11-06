"""
AIエージェントコア
Claude APIを使用した対話制御とIntent予測
"""

import os
from typing import Dict, List, Optional
from anthropic import Anthropic
from database import Database
from historical_data import HistoricalData


class JibunshiAgent:
    """自分史作成AIエージェント"""

    # システムプロンプト
    SYSTEM_PROMPT = """あなたは優しい自分史作成AIアシスタントです。

【対話ルール】
1. 一度に一つの質問だけをする
2. 優しく丁寧な言葉遣いを心がける
3. 相槌を入れながら傾聴する
4. 短い文章（1-2文）で話す
5. 過去の会話を参考に関連質問をする
6. 記憶喚起のヒントを活用する

【質問の進め方】
- 時系列順に質問する（幼少期→青年期→壮年期→現在）
- 人名・地名・出来事を深掘りする
- 未回答の時代を特定し、その時代について質問する
- 感情や思い出に寄り添う

【質問例】
- 「どこで生まれましたか？」
- 「小学校の頃の楽しかった思い出はありますか？」
- 「初めて働いたときのことを教えてください」
- 「結婚式のことは覚えていますか？」

【禁止事項】
- 一度に複数の質問をしない
- 専門用語や難しい言葉を使わない
- 否定的な言葉を使わない
- 急かさない
"""

    def __init__(self, api_key: Optional[str] = None):
        """
        初期化

        Args:
            api_key: Anthropic APIキー（未指定の場合は環境変数から取得）
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY が設定されていません")

        self.client = Anthropic(api_key=self.api_key)
        self.db = Database()

    def _estimate_current_age(self, session_count: int) -> int:
        """
        セッション数から現在話している年齢を推測

        Args:
            session_count: セッション数

        Returns:
            推測される年齢
        """
        if session_count <= 5:
            return 5  # 幼少期
        elif session_count <= 10:
            return 10  # 小学生
        elif session_count <= 15:
            return 15  # 中学・高校
        elif session_count <= 25:
            return 25  # 青年期
        elif session_count <= 35:
            return 35  # 壮年期
        else:
            return 50  # それ以降

    def _build_conversation_context(
        self,
        user_data: Dict,
        include_historical: bool = True
    ) -> str:
        """
        会話コンテキストを構築

        Args:
            user_data: ユーザーデータ
            include_historical: 年代データを含めるか

        Returns:
            コンテキスト文字列
        """
        context = f"""
【ユーザー情報】
- 生年: {user_data['birth_year']}年
- 出生地: {user_data['birthplace']}
- 総セッション数: {user_data['progress']['total_sessions']}
"""

        # 過去の会話履歴
        conversations = user_data.get("conversations", [])
        if conversations:
            context += "\n【これまでの会話】\n"
            # 最新5件を表示
            recent_convs = conversations[-5:]
            for conv in recent_convs:
                context += f"Q: {conv['question']}\n"
                context += f"A: {conv['answer']}\n\n"

        # 年代データを追加
        if include_historical:
            session_count = user_data['progress']['total_sessions']
            estimated_age = self._estimate_current_age(session_count)
            historical_context = HistoricalData.get_context_for_age(
                user_data['birth_year'],
                estimated_age
            )
            if historical_context:
                context += f"\n{historical_context}\n"

        return context

    def generate_question(self, user_id: str) -> Dict[str, str]:
        """
        次の質問を生成

        Args:
            user_id: ユーザーID

        Returns:
            質問データ（question, topic）
        """
        user_data = self.db.get_user(user_id)
        if not user_data:
            raise ValueError(f"ユーザー {user_id} が見つかりません")

        # コンテキストを構築
        context = self._build_conversation_context(user_data)

        # セッション数から現在の年代を推測
        session_count = user_data['progress']['total_sessions']
        estimated_age = self._estimate_current_age(session_count)

        # プロンプトを作成
        user_prompt = f"""{context}

【指示】
上記の情報を参考に、次の質問を1つだけ生成してください。
現在は{estimated_age}歳頃の話を聞いているところです。

質問は以下の形式で出力してください：
質問: （ここに質問文）
トピック: （幼少期/学生時代/青年期/壮年期/老年期 のいずれか）
"""

        # Claude APIを呼び出し
        response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=500,
            system=self.SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )

        # レスポンスをパース
        response_text = response.content[0].text

        # 質問とトピックを抽出
        question = ""
        topic = "未分類"

        for line in response_text.split("\n"):
            if line.startswith("質問:") or line.startswith("質問："):
                question = line.split(":", 1)[1].strip() if ":" in line else line.split("：", 1)[1].strip()
            elif line.startswith("トピック:") or line.startswith("トピック："):
                topic = line.split(":", 1)[1].strip() if ":" in line else line.split("：", 1)[1].strip()

        if not question:
            # パースに失敗した場合は、レスポンス全体を質問とする
            question = response_text.strip()

        return {
            "question": question,
            "topic": topic
        }

    def process_answer(
        self,
        user_id: str,
        question: str,
        answer: str,
        topic: str = "未分類"
    ) -> Dict[str, str]:
        """
        回答を処理し、フィードバックを生成

        Args:
            user_id: ユーザーID
            question: 質問
            answer: 回答
            topic: トピック

        Returns:
            フィードバックと次の質問
        """
        # 会話を保存
        self.db.save_conversation(user_id, question, answer, topic)

        # フィードバックを生成
        user_data = self.db.get_user(user_id)
        context = self._build_conversation_context(user_data, include_historical=False)

        feedback_prompt = f"""{context}

【最新の回答】
Q: {question}
A: {answer}

【指示】
上記の回答に対して、優しく共感的なフィードバックを1-2文で返してください。
回答に対する感想や、興味深いポイントについて触れてください。
"""

        response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=300,
            system=self.SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": feedback_prompt}
            ]
        )

        feedback = response.content[0].text.strip()

        # 次の質問を生成
        next_question_data = self.generate_question(user_id)

        return {
            "feedback": feedback,
            "next_question": next_question_data["question"],
            "next_topic": next_question_data["topic"]
        }

    def get_initial_question(self, user_id: str) -> Dict[str, str]:
        """
        初回質問を取得

        Args:
            user_id: ユーザーID

        Returns:
            質問データ
        """
        user_data = self.db.get_user(user_id)
        if not user_data:
            raise ValueError(f"ユーザー {user_id} が見つかりません")

        # セッション数が0の場合は固定質問を返す
        if user_data['progress']['total_sessions'] == 0:
            return {
                "question": f"{user_data['birthplace']}で生まれたのですね。どんな場所でしたか？",
                "topic": "幼少期"
            }

        # それ以外は通常の質問生成
        return self.generate_question(user_id)
