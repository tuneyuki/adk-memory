import os
from google.adk.agents import Agent
from google.adk.tools import load_memory
from google.adk.runners import Runner, InMemorySessionService
from google.adk.memory import VertexAiMemoryBankService

class ChatbotAgent(Agent):
    """Custom agent class for the chatbot app."""
    model: str = "gemini-2.5-flash"
    instruction: str = "You are a helpful AI assistant. If asked about past conversations, use the 'load_memory' tool to retrieve information."
    tools: list = [load_memory]

def create_chatbot_runner(app_name: str) -> Runner:
    """Creates/Initializes the Runner with Agent, Memory, and Session services."""
    
    # 1. Environment check
    if not os.getenv("GOOGLE_API_KEY"):
         raise ValueError("GOOGLE_API_KEY not found.")

    # 2. Config
    project_id = os.getenv("VERTEX_PROJECT_ID")
    location = os.getenv("VERTEX_LOCATION")
    agent_engine_id = os.getenv("VERTEX_AGENT_ENGINE_ID")

    if not all([project_id, location, agent_engine_id]):
         print("WARNING: Vertex AI configuration missing in create_chatbot_runner.")

    # 3. Initialize Components
    agent = ChatbotAgent(name="chatbot")
    session_service = InMemorySessionService()
    
    memory_service = None
    if project_id and location and agent_engine_id:
        memory_service = VertexAiMemoryBankService(
            project=project_id,
            location=location,
            agent_engine_id=agent_engine_id
        )
    
    # 4. Create Runner
    runner = Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service,
        memory_service=memory_service
    )
    
    return runner
