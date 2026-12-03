"""Лаунчер дашборда: запускает Streamlit (если ещё не запущен) и открывает браузер.

Запускается двойным кликом по «Запуск дашборда.bat» (через pythonw, без консоли).
"""
import socket
import subprocess
import sys
import time
import traceback
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = 8501
LOG = ROOT / "app" / "launcher.log"


def port_open(port: int, timeout: float = 0.4) -> bool:
    with socket.socket() as sock:
        sock.settimeout(timeout)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def main() -> None:
    if not port_open(PORT):
        py = Path(sys.executable)
        exe = py.with_name("pythonw.exe")
        if not exe.exists():
            exe = py
        subprocess.Popen(
            [str(exe), "-m", "streamlit", "run", str(ROOT / "app" / "app.py"),
             "--server.headless", "true", "--server.port", str(PORT)],
            cwd=str(ROOT),
            creationflags=0x00000008,  # DETACHED_PROCESS
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(60):
            time.sleep(0.5)
            if port_open(PORT):
                break
    webbrowser.open(f"http://localhost:{PORT}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        LOG.write_text(traceback.format_exc(), encoding="utf-8")
        raise
