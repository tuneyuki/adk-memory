
import os
import vertexai
from dotenv import load_dotenv
from collections import defaultdict

load_dotenv()

project_id = os.getenv("VERTEX_PROJECT_ID")
location = os.getenv("VERTEX_LOCATION")
agent_engine_id = os.getenv("VERTEX_AGENT_ENGINE_ID")

if not all([project_id, location, agent_engine_id]):
    print("Environment variables missing.")
    exit(1)

resource_name = f"projects/{project_id}/locations/{location}/reasoningEngines/{agent_engine_id}"
print(f"Listing memories for: {resource_name}")

try:
    client = vertexai.Client(project=project_id, location=location)
    
    # client.agent_engines.list_memories might perform pagination
    # let's assume it returns an iterable of memories
    
    # Use the recommended API
    if hasattr(client.agent_engines, 'memories') and hasattr(client.agent_engines.memories, 'list'):
        memories_pager = client.agent_engines.memories.list(name=resource_name)
        
        grouped_memories = defaultdict(list)
        
        count = 0
        for memory in memories_pager:
            # We still categorize them for grouping headers
            topics = getattr(memory, 'topics', [])
            topic_label = "Uncategorized"
            if topics:
                t = topics[0]
                if hasattr(t, 'custom_memory_topic_label') and t.custom_memory_topic_label:
                    topic_label = t.custom_memory_topic_label
                elif hasattr(t, 'managed_memory_topic') and t.managed_memory_topic:
                     topic_label = str(t.managed_memory_topic)
            
            grouped_memories[topic_label].append(memory)

        for topic, memories in grouped_memories.items():
            print(f"\n## Topic: {topic}")
            for i, mem in enumerate(memories, 1):
                print(f"--- Memory [{i}] ---")
                print(mem)


                
    else:
        # Fallback for older SDK versions
        print("client.agent_engines.memories.list not found, trying deprecated list_memories...")
        memories_pager = client.agent_engines.list_memories(name=resource_name)
        for memory in memories_pager:
             print(memory)

            



except Exception as e:
    print(f"Error listing memories: {e}")
    # Fallback to GAPIC if SDK wrapper is missing
    try:
        from google.cloud import aiplatform_v1beta1
        client_options = {"api_endpoint": f"{location}-aiplatform.googleapis.com"}
        client = aiplatform_v1beta1.ReasoningEngineServiceClient(client_options=client_options)
        # GAPIC might not have list_memories directly on ReasoningEngineService?
        # Actually Memory is a sub-resource? 
        # The blog said `client.agent_engines.list_memories` so SDK likely has it.
    except:
        pass
