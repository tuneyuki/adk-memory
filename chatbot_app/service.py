import traceback
from google.genai.types import Content, Part
from .agent import create_chatbot_runner

class ChatService:
    def __init__(self, app_name: str = "chatbot_app", debug: bool = False):
        self.app_name = app_name
        self.debug = debug
        self.runner = None
        self.is_available = False
        self.init_error = ""
        
        self._initialize()

    def _initialize(self):
        try:
            self.runner = create_chatbot_runner(self.app_name)
            self.is_available = True
            print(f"Google ADK Runner initialized successfully (via agent.py).")
        except Exception as e:
            self.is_available = False
            self.init_error = f"Runner init failed: {str(e)}"
            print(self.init_error)

    async def get_response(self, message: str, user_id: str = "default_user", session_id: str = "default_session") -> str:
        if not self.is_available or not self.runner:
            return "AIエージェントが利用できません。"

        bot_response_text = ""
        try:
            # セッションの確保 (Runner内部で管理されるが、手動で確保したい場合は session_service にアクセス)
            # ここではシンプルに runner.run_async に任せる前段として、セッション作成だけ確認しておくのが安全
            session_service = self.runner.session_service
            session = await session_service.get_session(app_name=self.app_name, user_id=user_id, session_id=session_id)
            if not session:
                await session_service.create_session(app_name=self.app_name, user_id=user_id, session_id=session_id)

            # メッセージ作成
            content = Content(role="user", parts=[Part(text=message)])
            
            # デバッグログ (必要に応じて復活させるが、service.pyを薄くするため最低限に)
            if self.debug:
               print(f"[DEBUG] Processing message for session: {session_id}")

            # エージェント実行
            async for event in self.runner.run_async(user_id=user_id, session_id=session_id, new_message=content):
                 # ツール呼び出しなどのログは、必要ならここで print する
                 if self.debug and event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.function_call:
                             print(f"[DEBUG] Tool Call: {part.function_call.name}")
                        if part.text:
                             bot_response_text += part.text
            
            # 会話終了後、メモリに保存 (Service層で明示的にやるか、Runnerに任せるか。現状Runnerは自動保存しないのでここでやる)
            if self.runner.memory_service:
                current_session = await session_service.get_session(app_name=self.app_name, user_id=user_id, session_id=session_id)
                if current_session:
                    await self.runner.memory_service.add_session_to_memory(current_session)
                    print(f"Session {session_id} saved to memory.")
                            
        except Exception as e:
            bot_response_text = f"Error: {str(e)}"
            print(f"Chat error: {e}")
            traceback.print_exc()
            
        return bot_response_text
