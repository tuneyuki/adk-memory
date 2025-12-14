# ADK Memory Chatbot

Google ADK (Agent Development Kit) と Vertex AI Agent Engine を使用した、記憶を持つチャットボットアプリケーションです。
FastAPI と HTMX を組み合わせ、軽量かつインタラクティブな Web UI を提供します。

> [!NOTE]
> このプロジェクトは、Google ADK の Memory 機能（特に `VertexAiMemoryBankService`）の挙動を調査・検証するために作成されたサンプルアプリケーションです。

## 主な機能

- **パーソナライズされた記憶**: 会話履歴からユーザーの情報を学習し、記憶します（`VertexAiMemoryBankService`）。
- **カスタム記憶トピック**: 特に「ユーザーの困りごと (USER_TROUBLE)」を重点的に記憶するように構成されています。
- **モダンな Web UI**: FastAPI + Jinja2 + HTMX による、SPA 風の快適なチャットインターフェース。
- **高速な開発体験**: `uv` による高速なパッケージ管理と環境構築。

## セットアップと実行

このプロジェクトは `uv` を使用して管理されています。

### 1. 環境変数の設定

`.env` ファイルをプロジェクトルートに作成し、以下の環境変数を設定してください。
特に `VERTEX_AGENT_ENGINE_ID` は、`tools/create_memory_bank.py` を実行して Agent Engine を作成した後に取得・設定する必要があります。

```bash
# Google AI Studio または Cloud Console から取得した API キー
GOOGLE_API_KEY=your_api_key

# Google Cloud プロジェクト ID
VERTEX_PROJECT_ID=your_cloud_project_id

# リージョン (例: us-central1)
VERTEX_LOCATION=us-central1

# tools/create_memory_bank.py 実行後に発行される ID を記載
VERTEX_AGENT_ENGINE_ID=your_agent_engine_id
```

### 2. 依存関係のインストール

```bash
uv sync
```

### 3. アプリケーションの起動

開発サーバーを起動します。

```bash
uv run uvicorn main:app --reload
```

ブラウザで `http://localhost:8000` にアクセスしてください。

## ツール (Tools) の説明

## ツール (Tools) の説明

このプロジェクトで Memory 機能（`VertexAiMemoryBankService`）を利用するためには、**Google Cloud プロジェクト** および **Vertex AI Agent Engine のインスタンス** が必要です。  
`tools/` ディレクトリに含まれるスクリプトは、これらのクラウド上のリソースをセットアップしたり、動作状況（記憶の内容など）を確認したりするための運用補助ツールです。

実行する際は `uv run tools/スクリプト名.py` のように実行してください。

### 1. `tools/create_memory_bank.py`

**メモリバンク (Agent Engine) の作成**
カスタム記憶トピック（例: `USER_TROUBLE`）を含む設定で、新しい Agent Engine を Vertex AI 上に作成します。
作成された Engine ID は `.env` に自動的に反映されます。

### 2. `tools/list_memories_by_topic.py`

**記憶の確認**
現在の Agent Engine に保存されている記憶（Memory）を、トピックごとにグループ化して一覧表示します。
ボットが何を覚えているかを確認するのに便利です。

### 3. `tools/provision_reasoning_engine.py`

**推論エンジンのデプロイ**
`chatbot_app/agent.py` で定義された `ChatbotAgent` ロジック自体を、Vertex AI Reasoning Engine としてクラウド上にデプロイします。
（ローカル実行ではなく、クラウドで完結させる場合に使用）

### 4. `tools/check_env.py`

**環境設定チェック**
必要な環境変数や認証情報が正しく設定されているかを確認するための診断スクリプトです。
動かないときはまずこれを実行してください。

## ディレクトリ構成

- `chatbot_app/`: アプリケーションのコアロジック (Service, Agent)
- `templates/`: HTML テンプレート (Jinja2)
- `static/`: 静的ファイル (CSS)
- `tools/`: 運用管理用スクリプト
- `main.py`: FastAPI アプリケーションエントリーポイント
