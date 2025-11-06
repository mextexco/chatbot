"""
音声合成エンジン
Google TTS（無料）とOpenAI TTS（有料）をサポート
"""

import os
from typing import Optional
from gtts import gTTS
from openai import OpenAI


class TTSEngine:
    """音声合成エンジンクラス"""

    def __init__(self, openai_api_key: Optional[str] = None):
        """
        初期化

        Args:
            openai_api_key: OpenAI APIキー（未指定の場合は環境変数から取得）
        """
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if self.openai_api_key:
            self.openai_client = OpenAI(api_key=self.openai_api_key)
        else:
            self.openai_client = None

    def text_to_speech_gtts(
        self,
        text: str,
        output_path: str,
        lang: str = "ja"
    ) -> str:
        """
        Google TTSで音声生成（無料）

        Args:
            text: 変換するテキスト
            output_path: 出力ファイルパス
            lang: 言語コード

        Returns:
            出力ファイルパス
        """
        try:
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(output_path)
            return output_path
        except Exception as e:
            raise RuntimeError(f"Google TTS エラー: {str(e)}")

    def text_to_speech_openai(
        self,
        text: str,
        output_path: str,
        voice: str = "alloy",
        model: str = "tts-1"
    ) -> str:
        """
        OpenAI TTSで音声生成（有料・高品質）

        Args:
            text: 変換するテキスト
            output_path: 出力ファイルパス
            voice: 音声タイプ（alloy, echo, fable, onyx, nova, shimmer）
            model: モデル（tts-1 または tts-1-hd）

        Returns:
            出力ファイルパス
        """
        if not self.openai_client:
            raise ValueError("OpenAI APIキーが設定されていません")

        try:
            response = self.openai_client.audio.speech.create(
                model=model,
                voice=voice,
                input=text
            )

            response.stream_to_file(output_path)
            return output_path
        except Exception as e:
            raise RuntimeError(f"OpenAI TTS エラー: {str(e)}")

    def generate_audio(
        self,
        text: str,
        output_path: str,
        engine: str = "gtts",
        **kwargs
    ) -> str:
        """
        音声生成（エンジン自動選択）

        Args:
            text: 変換するテキスト
            output_path: 出力ファイルパス
            engine: エンジン（"gtts" または "openai"）
            **kwargs: 各エンジン固有のパラメータ

        Returns:
            出力ファイルパス
        """
        if engine == "openai":
            return self.text_to_speech_openai(text, output_path, **kwargs)
        else:
            return self.text_to_speech_gtts(text, output_path, **kwargs)

    def save_audio(self, audio_data: bytes, output_path: str) -> str:
        """
        音声データをファイルに保存

        Args:
            audio_data: 音声データ
            output_path: 出力ファイルパス

        Returns:
            出力ファイルパス
        """
        with open(output_path, "wb") as f:
            f.write(audio_data)
        return output_path

    @staticmethod
    def is_openai_available(api_key: Optional[str] = None) -> bool:
        """
        OpenAI TTSが利用可能か確認

        Args:
            api_key: APIキー

        Returns:
            利用可能な場合True
        """
        key = api_key or os.getenv("OPENAI_API_KEY")
        return key is not None and len(key) > 0
