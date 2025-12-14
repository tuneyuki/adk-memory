
import sys
import os

# Add parent directory to path to allow importing chatbot_app
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import vertexai
from vertexai.preview import reasoning_engines
from chatbot_app.agent import ChatbotAgent # Import the actual agent class we use
from dotenv import load_dotenv

load_dotenv()

project_id = os.getenv("VERTEX_PROJECT_ID")
location = os.getenv("VERTEX_LOCATION")
staging_bucket = os.getenv("STAGING_BUCKET", "gs://tuneyuki-bucket-if-exists") # Need a bucket?

if not project_id or not location:
    print("Project/Location missing.")
    exit(1)

vertexai.init(project=project_id, location=location, staging_bucket=staging_bucket)

memory_customization = [
    {
        "memory_topics": [
            {"managed_memory_topic": {"managed_topic_enum": "USER_PERSONAL_INFO"}},
            {"managed_memory_topic": {"managed_topic_enum": "USER_PREFERENCES"}},
            {"managed_memory_topic": {"managed_topic_enum": "KEY_CONVERSATION_DETAILS"}},
            {
                "custom_memory_topic": {
                    "label": "USER_TROUBLE",
                    "description": "Extract any problems, issues, or troubles the user is facing or complaining about. Focus on technical issues, bugs, or life difficulties mentioned."
                }
            }
        ]
    }
]

print("Creating new Reasoning Engine with Memory Config...")

try:
    # Create the engine
    # We pass the class ChatbotAgent. 
    # Requirements might be needed if not local.
    
    remote_app = reasoning_engines.ReasoningEngine.create(
        ChatbotAgent(name="chatbot"),
        requirements=["google-adk", "google-cloud-aiplatform", "python-dotenv", "fastapi", "uvicorn", "jinja2"],
        display_name="chatbot-with-memory-troubles",
        description="Chatbot with Vertex AI Memory and custom trouble topic",
        enable_memory=True, # Important!
        memory_bank_config={
            "customization_configs": memory_customization
        }
    )
    
    print("Creation complete!")
    print(f"Name: {remote_app.resource_name}")
    print(f"ID: {remote_app.resource_name.split('/')[-1]}")
    
    # We should update .env manually or inform user
    
except Exception as e:
    print(f"Creation failed: {e}")
