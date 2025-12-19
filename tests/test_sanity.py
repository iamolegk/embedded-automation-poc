import os
import signal
import subprocess
import time
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
LOG_DIR = BASE / "logs"
LOG_FILE = LOG_DIR / "device.log"
APP = BASE / "device_app.sh"

def start_app() -> int:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen(
        ["bash", str(APP)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    return p.pid

def is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True

def stop_app(pid: int) -> None:
    if not is_alive(pid):
        return
    os.kill(pid, signal.SIGTERM)
    for _ in range(15):
        if not is_alive(pid):
            return
        time.sleep(0.2)
    os.kill(pid, signal.SIGKILL)

def wait_heartbeat(timeout_s: int = 10) -> None:
    start = time.time()
    last_size = LOG_FILE.stat().st_size if LOG_FILE.exists() else 0
    while time.time() - start < timeout_s:
        if LOG_FILE.exists():
            size = LOG_FILE.stat().st_size
            if size > last_size:
                tail = LOG_FILE.read_text(errors="replace").splitlines()[-80:]
                if any("heartbeat" in ln for ln in tail):
                    return
                last_size = size
        time.sleep(0.5)
    raise TimeoutError("No heartbeat detected")

def tail_lines(n: int = 200):
    if not LOG_FILE.exists():
        return []
    return LOG_FILE.read_text(errors="replace").splitlines()[-n:]

def test_app_produces_heartbeat():
    pid = start_app()
    try:
        assert is_alive(pid), "Process not alive right after start"
        wait_heartbeat(timeout_s=10)
    finally:
        stop_app(pid)

def test_no_error_in_log_tail():
    pid = start_app()
    try:
        wait_heartbeat(timeout_s=10)
        errors = [ln for ln in tail_lines(200) if "error" in ln.lower()]
        assert not errors, "Found ERROR in log tail:\n" + "\n".join(errors[-5:])
    finally:
        stop_app(pid)
