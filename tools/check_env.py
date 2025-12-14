
import os
import sys
from dotenv import load_dotenv

print("Checking environment and dependencies...")

# 1. Check Dependencies
dependencies = [
    "fastapi",
    "uvicorn",
    "jinja2",
    "multipart", # python-multipart usually imports as multipart or is used by fastapi
    "google.adk",
    "google.genai",
    "google.cloud.aiplatform"
]

missing_deps = []
for dep in dependencies:
    try:
        if dep == "multipart":
            import multipart
        elif dep == "google.adk":
            import google.adk
        elif dep == "google.genai":
            import google.genai
        elif dep == "google.cloud.aiplatform":
            import google.cloud.aiplatform
        else:
            __import__(dep)
        print(f"[OK] Dependency found: {dep}")
    except ImportError:
        missing_deps.append(dep)
        print(f"[FAIL] Dependency missing: {dep}")

# 2. Check Environment Variables
load_dotenv()

required_vars = [
    "GOOGLE_API_KEY",
    "VERTEX_PROJECT_ID",
    "VERTEX_LOCATION",
    "VERTEX_AGENT_ENGINE_ID"
]

missing_vars = []
for var in required_vars:
    value = os.getenv(var)
    if value:
        # Mask part of the key for security in logs
        masked_val = value[:4] + "*" * (len(value)-4) if len(value) > 4 else "****"
        print(f"[OK] Env var found: {var} (Value starts with: {value[:2]}...)")
    else:
        missing_vars.append(var)
        print(f"[FAIL] Env var missing: {var}")

if missing_vars:
    print(f"\nERROR: The following environment variables are missing in .env: {', '.join(missing_vars)}")

if missing_deps:
    print(f"\nERROR: The following Python packages are missing: {', '.join(missing_deps)}")
    print("Please install them using pip.")

if not missing_vars and not missing_deps:
    print("\nSUCCESS: All configurations and dependencies look correct!")
