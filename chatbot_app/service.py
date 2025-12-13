import os
from google.adk.runners import Runner, InMemorySessionService
from google.genai.types import Content, Part
from .agent import ChatbotAgent

class ChatService:
    def __init__(self, app_name: str = "chatbot_app"):
        self.app_name = app_name
        self.runner = None
        self.session_service = None
        self.is_available = False
        self.init_error = ""
        
        self._initialize()

    def _initialize(self):
        if not os.getenv("GOOGLE_API_KEY"):
            self.is_available = False
            self.init_error = "GOOGLE_API_KEY not found."
            print(self.init_error)
            return

        try:
            # Agentの初期化
            agent = ChatbotAgent(name="chatbot")
            
            # SessionServiceとRunnerの初期化
            self.session_service = InMemorySessionService()
            self.runner = Runner(
                agent=agent,
                app_name=self.app_name,
                session_service=self.session_service
            )
            
            self.is_available = True
            print(f"Google ADK Runner initialized successfully.")
            
        except Exception as e:
            self.is_available = False
            self.init_error = f"Agent/Runner init failed: {str(e)}"
            print(self.init_error)

    async def get_response(self, message: str, user_id: str = "default_user", session_id: str = "default_session") -> str:
        if not self.is_available or not self.runner or not self.session_service:
            return "AIエージェントが利用できません。"

        bot_response_text = ""
        try:
            # セッション確認・作成
            session = await self.session_service.get_session(app_name=self.app_name, user_id=user_id, session_id=session_id)
            if not session:
                await self.session_service.create_session(app_name=self.app_name, user_id=user_id, session_id=session_id)

            # メッセージ作成
            content = Content(role="user", parts=[Part(text=message)])
            
            # エージェント実行
            async for event in self.runner.run_async(user_id=user_id, session_id=session_id, new_message=content):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            bot_response_text += part.text
                            
        except Exception as e:
            bot_response_text = f"Error: {str(e)}"
            print(f"Chat error: {e}")
            import traceback
            traceback.print_exc()
            
        return bot_response_text
