"""
データベース管理モジュール
ユーザー情報と会話履歴をJSON形式で管理
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class Database:
    """JSONベースのデータベース管理クラス"""

    def __init__(self, data_dir: str = "data"):
        """
        初期化

        Args:
            data_dir: データ保存ディレクトリ
        """
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def _get_user_file_path(self, user_id: str) -> str:
        """ユーザーのファイルパスを取得"""
        return os.path.join(self.data_dir, f"{user_id}.json")

    def create_user(self, user_id: str, birth_year: int, birthplace: str) -> Dict:
        """
        新規ユーザーを作成

        Args:
            user_id: ユーザーID
            birth_year: 生年
            birthplace: 出生地

        Returns:
            作成されたユーザーデータ
        """
        user_data = {
            "user_id": user_id,
            "birth_year": birth_year,
            "birthplace": birthplace,
            "created_at": datetime.now().isoformat(),
            "conversations": [],
            "progress": {
                "total_sessions": 0,
                "completion_percentage": 0
            }
        }

        file_path = self._get_user_file_path(user_id)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(user_data, f, ensure_ascii=False, indent=2)

        return user_data

    def get_user(self, user_id: str) -> Optional[Dict]:
        """
        ユーザー情報を取得

        Args:
            user_id: ユーザーID

        Returns:
            ユーザーデータ（存在しない場合はNone）
        """
        file_path = self._get_user_file_path(user_id)

        if not os.path.exists(file_path):
            return None

        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_conversation(
        self,
        user_id: str,
        question: str,
        answer: str,
        topic: str = "未分類"
    ) -> bool:
        """
        会話を保存

        Args:
            user_id: ユーザーID
            question: 質問
            answer: 回答
            topic: トピック

        Returns:
            保存成功の可否
        """
        user_data = self.get_user(user_id)
        if user_data is None:
            return False

        conversation = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "answer": answer,
            "topic": topic
        }

        user_data["conversations"].append(conversation)

        # 進捗を更新
        user_data["progress"]["total_sessions"] = len(user_data["conversations"])
        # 完成度を計算（50セッションを100%とする）
        user_data["progress"]["completion_percentage"] = min(
            100,
            (len(user_data["conversations"]) / 50) * 100
        )

        file_path = self._get_user_file_path(user_id)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(user_data, f, ensure_ascii=False, indent=2)

        return True

    def get_conversation_history(self, user_id: str) -> List[Dict]:
        """
        会話履歴を取得

        Args:
            user_id: ユーザーID

        Returns:
            会話履歴のリスト
        """
        user_data = self.get_user(user_id)
        if user_data is None:
            return []

        return user_data.get("conversations", [])

    def export_text(self, user_id: str) -> str:
        """
        全会話をテキスト形式でエクスポート

        Args:
            user_id: ユーザーID

        Returns:
            フォーマットされたテキスト
        """
        user_data = self.get_user(user_id)
        if user_data is None:
            return ""

        # ヘッダー
        text = f"{'='*60}\n"
        text += f"自分史: {user_data['user_id']} 様\n"
        text += f"生年: {user_data['birth_year']}年\n"
        text += f"出生地: {user_data['birthplace']}\n"
        text += f"作成日: {user_data['created_at']}\n"
        text += f"{'='*60}\n\n"

        # 会話履歴
        conversations = user_data.get("conversations", [])
        for i, conv in enumerate(conversations, 1):
            timestamp = conv.get("timestamp", "")
            question = conv.get("question", "")
            answer = conv.get("answer", "")
            topic = conv.get("topic", "未分類")

            text += f"[セッション {i}] - {topic}\n"
            text += f"日時: {timestamp}\n"
            text += f"\nQ: {question}\n"
            text += f"A: {answer}\n"
            text += f"{'-'*60}\n\n"

        # フッター
        text += f"{'='*60}\n"
        text += f"総セッション数: {user_data['progress']['total_sessions']}\n"
        text += f"完成度: {user_data['progress']['completion_percentage']:.1f}%\n"
        text += f"{'='*60}\n"

        return text

    def get_progress(self, user_id: str) -> Optional[Dict]:
        """
        進捗情報を取得

        Args:
            user_id: ユーザーID

        Returns:
            進捗情報
        """
        user_data = self.get_user(user_id)
        if user_data is None:
            return None

        return user_data.get("progress", {})

    def user_exists(self, user_id: str) -> bool:
        """
        ユーザーが存在するか確認

        Args:
            user_id: ユーザーID

        Returns:
            存在する場合True
        """
        return os.path.exists(self._get_user_file_path(user_id))
