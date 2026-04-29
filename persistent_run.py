import subprocess
import time
import sys

def start_backend():
    print("Starting backend...")
    return subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", "8001"])

def start_frontend():
    print("Starting frontend...")
    return subprocess.Popen([sys.executable, "-m", "streamlit", "run", "frontend/app.py", "--server.port", "8501"])

if __name__ == "__main__":
    b = start_backend()
    time.sleep(5)
    f = start_frontend()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        b.terminate()
        f.terminate()
