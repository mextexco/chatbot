# 自分史作成AIエージェント「思い出語り」

高齢者が音声で語るだけで自分史が完成するAIエージェント

## 概要

「思い出語り」は、コンピューター操作が苦手な高齢者でも、簡単に人生の記録を残せるAIエージェントです。
AIが優しく質問を投げかけ、音声で回答するだけで自動的に自分史が作成されます。

### 主な特徴

- 🎤 **音声対話**: 音声で質問を聞き、音声で回答
- 🧠 **AI質問生成**: Claude AIが文脈を理解して適切な質問を自動生成
- 📅 **記憶喚起**: 年代別の社会データで思い出を引き出す
- 📝 **自動記録**: 会話履歴を自動保存
- 📊 **進捗管理**: 自分史の完成度を可視化
- 📄 **テキスト出力**: 完成した自分史をテキスト形式でエクスポート

## 技術スタック

- **Backend**: Python 3.8+, FastAPI
- **AI**: Claude API (Anthropic)
- **音声認識**: Whisper API (OpenAI)
- **音声合成**: Google TTS / OpenAI TTS
- **Database**: JSON (簡易実装)

## インストール

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd jibunshi-agent
```

### 2. 仮想環境の作成

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 4. 環境変数の設定

`.env.example`をコピーして`.env`を作成し、APIキーを設定します。

```bash
cp .env.example .env
```

`.env`ファイルを編集：

```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

## 使い方

### サーバーの起動

```bash
python main.py
```

サーバーは `http://localhost:8000` で起動します。

### API ドキュメント

起動後、以下のURLでSwagger UIにアクセスできます：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API エンドポイント

### ユーザー管理

#### ユーザー作成

```bash
curl -X POST http://localhost:8000/users/create \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "tanaka_taro",
    "birth_year": 1950,
    "birthplace": "東京都"
  }'
```

#### ユーザー情報取得

```bash
curl http://localhost:8000/users/tanaka_taro
```

### 対話機能

#### 質問生成

```bash
curl -X POST http://localhost:8000/question/generate \
  -H "Content-Type: application/json" \
  -d '{"user_id": "tanaka_taro"}'
```

#### 回答送信

```bash
curl -X POST http://localhost:8000/answer/submit \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "tanaka_taro",
    "question": "どこで生まれましたか？",
    "answer": "東京で生まれました",
    "topic": "幼少期"
  }'
```

#### 質問生成（音声付き）

```bash
curl -X POST http://localhost:8000/question/generate-with-audio \
  -H "Content-Type: application/json" \
  -d '{"user_id": "tanaka_taro"}' \
  --output question.mp3
```

### 音声処理

#### 音声認識（音声→テキスト）

```bash
curl -X POST http://localhost:8000/audio/transcribe \
  -F "file=@audio.mp3"
```

#### 音声合成（テキスト→音声）

```bash
curl -X POST http://localhost:8000/tts/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "こんにちは",
    "engine": "gtts"
  }' \
  --output output.mp3
```

### データ出力

#### テキストエクスポート

```bash
curl http://localhost:8000/export/tanaka_taro
```

#### 進捗確認

```bash
curl http://localhost:8000/progress/tanaka_taro
```

## プロジェクト構成

```
jibunshi-agent/
├── main.py              # FastAPIサーバー
├── agent.py             # AIエージェントコア
├── database.py          # データ管理
├── historical_data.py   # 年代データベース
├── tts_engine.py        # 音声合成エンジン
├── requirements.txt     # 依存パッケージ
├── .env                 # 環境変数（gitignore対象）
├── .env.example         # 環境変数テンプレート
├── .gitignore           # Git除外設定
├── README.md            # このファイル
└── data/                # ユーザーデータ保存先
    └── {user_id}.json
```

## 機能詳細

### 1. AI質問生成

Claude APIを使用して、文脈を理解した適切な質問を自動生成します。

- 時系列順に質問（幼少期→現在）
- 過去の回答から関連質問を生成
- 未回答の時代を特定して質問

### 2. 記憶喚起データベース

年代別の社会データで思い出を引き出します。

- 重大事件
- 流行歌・映画
- 物価（ラーメン、コーヒーなど）
- 時代背景

対応年代：1945年〜2020年（5年刻み）

### 3. 音声処理

#### 音声認識
- OpenAI Whisper APIを使用
- 高精度な日本語音声認識

#### 音声合成
- Google TTS（無料）
- OpenAI TTS（有料・高品質）

### 4. データ管理

ユーザーデータはJSON形式で保存されます。

```json
{
  "user_id": "tanaka_taro",
  "birth_year": 1950,
  "birthplace": "東京都",
  "created_at": "2025-10-26T12:00:00",
  "conversations": [
    {
      "timestamp": "2025-10-26T12:05:00",
      "question": "どこで生まれましたか？",
      "answer": "東京で生まれました",
      "topic": "幼少期"
    }
  ],
  "progress": {
    "total_sessions": 1,
    "completion_percentage": 2
  }
}
```

## 使用フロー

### 1. 初回セットアップ

1. ユーザー作成（ID、生年、出生地を登録）
2. 初回質問を取得

### 2. 日常の会話セッション

1. 質問を生成
2. 音声で質問を再生
3. ユーザーが音声で回答
4. 音声認識でテキスト化
5. 回答を保存
6. フィードバック＋次の質問

### 3. 完成・出力

1. 全会話をエクスポート
2. テキスト形式で保存
3. 製本・共有

## セキュリティ

- 音声データは文字化後に削除
- 会話内容はローカルに保存
- APIキーは環境変数で管理
- 第三者共有は明示的な同意のみ

## 今後の拡張予定

### フェーズ2
- 写真アップロード・管理
- PDF生成（製本用）
- 人生年表の自動生成
- 家族共有機能

### フェーズ3
- Webフロントエンド
- スマホアプリ
- ウェアラブル連携
- 自動通知機能

## トラブルシューティング

### APIキーエラー

```
ValueError: ANTHROPIC_API_KEY が設定されていません
```

→ `.env`ファイルにAPIキーが正しく設定されているか確認してください。

### 音声認識エラー

```
OpenAI APIキーが設定されていません
```

→ Whisper APIを使用するには、OpenAI APIキーが必要です。

### ポート競合

```
Address already in use
```

→ ポート8000が既に使用されている場合は、`main.py`の最終行でポート番号を変更してください。

```python
uvicorn.run(app, host="0.0.0.0", port=8001)
```

## ライセンス

MIT License

## 貢献

プルリクエストを歓迎します。大きな変更の場合は、まずissueを開いて変更内容を議論してください。

## お問い合わせ

質問や提案がある場合は、GitHubのissueを作成してください。
