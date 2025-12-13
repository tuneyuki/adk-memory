from google.adk.agents import Agent

class ChatbotAgent(Agent):
    """Custom agent class for the chatbot app."""
    model: str = "gemini-2.5-flash"
    instruction: str = "You are a helpful AI assistant."
