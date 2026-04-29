import subprocess
import sys
import time

def start():
    print("Starting frontend...")
    with open("frontend_log.txt", "w") as f:
        process = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "frontend/app.py", "--server.port", "8501"],
            stdout=f,
            stderr=f
        )
        print(f"Frontend started with PID {process.pid}")
        time.sleep(5)
        if process.poll() is None:
            print("Frontend is still running.")
        else:
            print(f"Frontend exited with code {process.returncode}")

if __name__ == "__main__":
    start()
