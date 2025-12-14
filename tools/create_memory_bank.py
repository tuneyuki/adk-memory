
import os
import vertexai
from dotenv import load_dotenv

load_dotenv()

project_id = os.getenv("VERTEX_PROJECT_ID")
location = os.getenv("VERTEX_LOCATION")

if not all([project_id, location]):
    print("Environment variables missing.")
    exit(1)

print(f"Creating Agent Engine (Memory Bank) in {project_id}/{location}...")

# Define the custom memory configuration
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

try:
    client = vertexai.Client(project=project_id, location=location)
    
    # Correct structure for config based on SDK inspection:
    # config (AgentEngineConfigDict) has 'context_spec' (ReasoningEngineContextSpecDict)
    # which has 'memory_bank_config' (ReasoningEngineContextSpecMemoryBankConfigDict)
    # which has 'customization_configs'
    
    config = {
        "context_spec": {
            "memory_bank_config": {
                "customization_configs": memory_customization
            }
        },
        "agent_framework": "google-adk" # It seems good practice to specify this
    }
    
    print("Sending create request with config...")
    
    # Create the Agent Engine (Memory Bank)
    # client.agent_engines.create(config=...)
    # Note: 'agent' param is None because we are creating a Memory Bank (Agent Engine without code) 
    # or an "Express Mode" style engine for use with client-side ADK.
    
    operation = client.agent_engines.create(
        config=config
    )
    
    print("Result:")
    # The operation might be an AgentEngine object directly or an LRO
    print(operation)
    
    if hasattr(operation, 'api_resource'):
        name = operation.api_resource.name
        print(f"Created Agent Engine Name: {name}")
        ae_id = name.split("/")[-1]
        print(f"Created Agent Engine ID: {ae_id}")
        
        # Helper to update .env
        env_file = ".env"
        # Check if .env exists, if not create it (though check_env passed so it should exist)
        if not os.path.exists(env_file):
            print("Warning: .env file not found to update.")
        else:
            with open(env_file, "r") as f:
                lines = f.readlines()
            
            new_lines = []
            found = False
            for line in lines:
                if line.startswith("VERTEX_AGENT_ENGINE_ID="):
                    new_lines.append(f"VERTEX_AGENT_ENGINE_ID={ae_id}\n")
                    found = True
                    print(f"Updating defined VERTEX_AGENT_ENGINE_ID to {ae_id}")
                else:
                    new_lines.append(line)
            if not found:
                new_lines.append(f"VERTEX_AGENT_ENGINE_ID={ae_id}\n")
                print(f"Appending VERTEX_AGENT_ENGINE_ID={ae_id}")
                
            with open(env_file, "w") as f:
                f.writelines(new_lines)
            print(f"Updated {env_file} with new ID.")
        
    else:
        print("Couldn't extract api_resource name from result. Please check output above.")

except Exception as e:
    print(f"Creation failed: {e}")
    import traceback
    traceback.print_exc()
