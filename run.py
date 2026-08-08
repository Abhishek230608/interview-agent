"""
Entry point script to start the AI Technical Interview Agent web server.
"""
import os
import sys
import uvicorn
from dotenv import load_dotenv

# Automatically set working directory to project root
project_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(project_dir)
if project_dir not in sys.path:
    sys.path.insert(0, project_dir)

    load_dotenv()
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "127.0.0.1")

      print(f"[+] Starting AI Technical Interview Agent on http://{host}:{port}")
    uvicorn.run("app.main:app", host=host, port=port, reload=True, app_dir=project_dir)