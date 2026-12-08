import subprocess
import webbrowser
import time
import socket

# Start Streamlit
subprocess.Popen(
    ["python", "-m", "streamlit", "run", "home.py"],
    shell=True
)

# Wait until Streamlit server is ready
url = "http://localhost:8501"

for _ in range(30):  # wait up to 30 seconds
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = s.connect_ex(("localhost", 8501))

    if result == 0:
        webbrowser.open(url)
        break

    time.sleep(1)
