"""
FastAPI サーバー
自分史作成AIエージェントのメインAPI
"""

import os
import tempfile
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI

from database import Database
from agent import JibunshiAgent
from tts_engine import TTSEngine

# 環境変数をロード
load_dotenv()

# FastAPIアプリケーション
app = FastAPI(
    title="自分史作成AIエージェント API",
    description="高齢者が音声で語るだけで自分史が完成するAIエージェント",
    version="1.0.0"
)

# 初期化
db = Database()
agent = JibunshiAgent()
tts = TTSEngine()
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) if os.getenv("OPENAI_API_KEY") else None


# リクエスト/レスポンスモデル
class CreateUserRequest(BaseModel):
    user_id: str
    birth_year: int
    birthplace: str


class GenerateQuestionRequest(BaseModel):
    user_id: str


class SubmitAnswerRequest(BaseModel):
    user_id: str
    question: str
    answer: str
    topic: Optional[str] = "未分類"


class TTSRequest(BaseModel):
    text: str
    engine: Optional[str] = "gtts"  # "gtts" or "openai"
    voice: Optional[str] = "alloy"  # OpenAI用


# ===========================
# ユーザー管理エンドポイント
# ===========================

@app.post("/users/create")
async def create_user(request: CreateUserRequest):
    """
    新規ユーザーを作成

    Args:
        request: ユーザー作成リクエスト

    Returns:
        作成されたユーザー情報
    """
    try:
        # 既存ユーザーチェック
        if db.user_exists(request.user_id):
            raise HTTPException(status_code=400, detail="ユーザーIDは既に存在します")

        # ユーザー作成
        user_data = db.create_user(
            request.user_id,
            request.birth_year,
            request.birthplace
        )

        return {
            "status": "success",
            "message": "ユーザーを作成しました",
            "user": user_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


@app.get("/users/{user_id}")
async def get_user(user_id: str):
    """
    ユーザー情報を取得

    Args:
        user_id: ユーザーID

    Returns:
        ユーザー情報
    """
    user_data = db.get_user(user_id)

    if not user_data:
        raise HTTPException(status_code=404, detail="ユーザーが見つかりません")

    return {
        "status": "success",
        "user": user_data
    }


# ===========================
# 対話エンドポイント
# ===========================

@app.post("/question/generate")
async def generate_question(request: GenerateQuestionRequest):
    """
    次の質問を生成

    Args:
        request: 質問生成リクエスト

    Returns:
        生成された質問
    """
    try:
        # ユーザー存在チェック
        if not db.user_exists(request.user_id):
            raise HTTPException(status_code=404, detail="ユーザーが見つかりません")

        # 質問を生成
        user_data = db.get_user(request.user_id)
        if user_data['progress']['total_sessions'] == 0:
            # 初回質問
            question_data = agent.get_initial_question(request.user_id)
        else:
            # 通常の質問生成
            question_data = agent.generate_question(request.user_id)

        return {
            "status": "success",
            "question": question_data["question"],
            "topic": question_data["topic"]
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


@app.post("/answer/submit")
async def submit_answer(request: SubmitAnswerRequest):
    """
    回答を送信し、フィードバックと次の質問を取得

    Args:
        request: 回答送信リクエスト

    Returns:
        フィードバックと次の質問
    """
    try:
        # ユーザー存在チェック
        if not db.user_exists(request.user_id):
            raise HTTPException(status_code=404, detail="ユーザーが見つかりません")

        # 回答を処理
        result = agent.process_answer(
            request.user_id,
            request.question,
            request.answer,
            request.topic
        )

        return {
            "status": "success",
            "feedback": result["feedback"],
            "next_question": result["next_question"],
            "next_topic": result["next_topic"]
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


@app.post("/question/generate-with-audio")
async def generate_question_with_audio(request: GenerateQuestionRequest):
    """
    質問を生成し、音声ファイルも返す

    Args:
        request: 質問生成リクエスト

    Returns:
        質問テキストと音声ファイルパス
    """
    try:
        # ユーザー存在チェック
        if not db.user_exists(request.user_id):
            raise HTTPException(status_code=404, detail="ユーザーが見つかりません")

        # 質問を生成
        user_data = db.get_user(request.user_id)
        if user_data['progress']['total_sessions'] == 0:
            question_data = agent.get_initial_question(request.user_id)
        else:
            question_data = agent.generate_question(request.user_id)

        # 音声を生成
        audio_path = f"/tmp/question_{request.user_id}.mp3"
        tts.generate_audio(question_data["question"], audio_path, engine="gtts")

        return FileResponse(
            audio_path,
            media_type="audio/mpeg",
            headers={
                "X-Question-Text": question_data["question"],
                "X-Question-Topic": question_data["topic"]
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


# ===========================
# 音声処理エンドポイント
# ===========================

@app.post("/audio/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """
    音声をテキストに変換

    Args:
        file: 音声ファイル

    Returns:
        変換されたテキスト
    """
    if not openai_client:
        raise HTTPException(status_code=500, detail="OpenAI APIキーが設定されていません")

    try:
        # 一時ファイルに保存
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        # Whisper APIで文字起こし
        with open(temp_file_path, "rb") as audio_file:
            transcript = openai_client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="ja"
            )

        # 一時ファイル削除
        os.remove(temp_file_path)

        return {
            "status": "success",
            "text": transcript.text
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


@app.post("/tts/generate")
async def generate_tts(request: TTSRequest):
    """
    テキストを音声に変換

    Args:
        request: TTS生成リクエスト

    Returns:
        音声ファイル
    """
    try:
        # 音声生成
        audio_path = f"/tmp/tts_{hash(request.text)}.mp3"

        if request.engine == "openai":
            tts.generate_audio(
                request.text,
                audio_path,
                engine="openai",
                voice=request.voice
            )
        else:
            tts.generate_audio(request.text, audio_path, engine="gtts")

        return FileResponse(audio_path, media_type="audio/mpeg")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


# ===========================
# データ出力エンドポイント
# ===========================

@app.get("/export/{user_id}")
async def export_text(user_id: str):
    """
    全会話をテキスト形式でエクスポート

    Args:
        user_id: ユーザーID

    Returns:
        テキスト形式の会話履歴
    """
    if not db.user_exists(user_id):
        raise HTTPException(status_code=404, detail="ユーザーが見つかりません")

    try:
        text_content = db.export_text(user_id)

        return JSONResponse(
            content={
                "status": "success",
                "user_id": user_id,
                "content": text_content
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


@app.get("/progress/{user_id}")
async def get_progress(user_id: str):
    """
    進捗情報を取得

    Args:
        user_id: ユーザーID

    Returns:
        進捗情報
    """
    if not db.user_exists(user_id):
        raise HTTPException(status_code=404, detail="ユーザーが見つかりません")

    try:
        progress = db.get_progress(user_id)

        return {
            "status": "success",
            "user_id": user_id,
            "progress": progress
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"エラーが発生しました: {str(e)}")


# ===========================
# ヘルスチェック
# ===========================

@app.get("/")
async def root():
    """ヘルスチェック"""
    return {
        "message": "自分史作成AIエージェント API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """ヘルスチェック"""
    return {
        "status": "healthy",
        "anthropic_api": bool(os.getenv("ANTHROPIC_API_KEY")),
        "openai_api": bool(os.getenv("OPENAI_API_KEY"))
    }


# ===========================
# サーバー起動
# ===========================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
