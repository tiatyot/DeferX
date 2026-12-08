`localhost refused to connect` usually means the browser opened **before Streamlit fully started**.

Your current code only waits 3 seconds:

```python id="d1wqcf"
time.sleep(3)
```

Sometimes Streamlit needs longer.

Use this improved version instead:

```python id="rw3ytf"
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
```

This version:

* waits until port `8501` is actually running
* prevents browser opening too early
* is much more reliable

---

Also check these important things:

## 1. Make Sure `home.py` Exists

Your folder should look like:

```text id="n2r2v6"
DeferX/
│
├── home.py
├── launch.py
```

---

## 2. Test Manually First

Run this manually first:

```bash id="2sj3rd"
python -m streamlit run home.py
```

If this fails, the launcher will also fail.

---

## 3. Streamlit Must Be Installed

Check:

```bash id="mhmgh8"
pip show streamlit
```

If not installed:

```bash id="3rklc0"
pip install streamlit
```

---

## 4. If Using PyInstaller

Sometimes PyInstaller cannot locate Python properly.

Better command:

```bash id="2eqv2q"
pyinstaller --onefile launch.py
```

Do NOT use `--noconsole` first while testing.

You want to see errors first.

---

## 5. Most Stable Version

Honestly, for internal company tools, this is usually the simplest and most stable approach:

Create `Run_DeferX.bat`

```bat id="qg1m1w"
@echo off
cd /d "%~dp0"
start http://localhost:8501
python -m streamlit run home.py
```

Advantages:

* super reliable
* easier than PyInstaller
* less antivirus false positives
* easier maintenance
* no localhost timing issue

Then:

* right-click
* Create Shortcut
* put on Desktop
* rename to “DeferX”

This is actually how many internal finance/admin tools are launched.
