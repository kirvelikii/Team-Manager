import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    local = Path(temp) / "src"
    shutil.copytree(root, local)

    def run(commands):
        return subprocess.run([sys.executable, "-B", str(local / "app.py")],
                              input=commands, capture_output=True, check=True,
                              env={**os.environ, "PYTHONUTF8": "1"},
                              encoding="utf-8").stdout

    assert "Frost" in run("2\n0\n")
    assert not (local.parent / "team.sqlite3").exists()
    session = "1\n" + "".join("2\n" + name + "\n" for name in "ABCDEFG")
    session += "2\na\n3\nОрбита\n01.12.2026 18:00\n1 2 3 4 5 6\n"
    session += "4\n1\n1 2 3 4 4\n4\n1\n1 2 3 4 7\n"
    session += "4\n1\n1 2 3 4 5\n1\n4\n1\n1 2 3 6 5\n0\n0\n"
    result = run(session)
    assert "Такой ник уже есть" in result
    assert result.count("Нужны пять разных игроков") == 2
    assert result.count("Записана карта") == 2
    saved = run("1\n5\n1\n0\n")
    assert "A / B / C / D / E" in saved and "A / B / C / F / E" in saved
    assert "Орбита   1:1" in saved and "нет данных" in saved
    assert "100.0%" in saved and saved.count("50.0%") == 4
    print(saved)
    print("OK")
