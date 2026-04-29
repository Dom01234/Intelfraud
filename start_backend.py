import subprocess
import sys
import time

def start():
    print("Starting backend...")
    with open("backend_log_v2.txt", "w") as f:
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", "8001"],
            stdout=f,
            stderr=f
        )
        print(f"Backend started with PID {process.pid}")
        time.sleep(5)
        if process.poll() is None:
            print("Backend is still running.")
        else:
            print(f"Backend exited with code {process.returncode}")

if __name__ == "__main__":
    start()
