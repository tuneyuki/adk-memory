from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from chatbot_app.service import ChatService

# 環境変数の読み込み
load_dotenv()

# ChatServiceの初期化
chat_service = ChatService(app_name="chatbot_app", debug=True)

app = FastAPI()

# テンプレートディレクトリのセットアップ
templates = Jinja2Templates(directory="templates")

# 静的ファイルディレクトリのセットアップ
app.mount("/static", StaticFiles(directory="static"), name="static")

# チャット履歴（簡易的なメモリ内保存）
chat_history = []

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """メインページを表示"""
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

@app.post("/chat/message")
async def chat_message(request: Request, message: str = Form(...), session_id: str = Form("default_session")):
    """チャットメッセージを処理し、レスポンスを返す"""
    
    # 履歴に追加
    chat_history.append({"role": "user", "content": message})
    
    # ChatServiceを使用して応答を取得
    bot_response_text = await chat_service.get_response(message, session_id=session_id)

    # 履歴に保存
    chat_history.append({"role": "bot", "content": bot_response_text})

    return templates.TemplateResponse(
        "message_bot.html",
        {"request": request, "bot_response": bot_response_text}
    )
