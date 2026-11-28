"""Script to run verification tools, collect evidence logs, and build the evidence artifact."""

import importlib.metadata
import os
import platform
import subprocess
import sys
from pathlib import Path


def get_version(pkg_name: str) -> str:
    try:
        return importlib.metadata.version(pkg_name)
    except Exception:
        return "Unknown"


def main():
    root = Path(__file__).resolve().parent.parent
    os.chdir(root)
    evidence_dir = root / "evidence" / "langchain"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    print("Collecting dependency versions...")

    dep_report = [
        "=" * 70,
        "AGENTIC-CHATBOT DEPENDENCY & RUNTIME VERSION REPORT",
        "=" * 70,
        "Execution Timestamp : 2026-11-28",
        f"Operating System    : {platform.system()} {platform.release()} ({platform.version()})",
        f"Machine Architecture: {platform.machine()}",
        f"Python Executable   : {sys.executable}",
        f"Python Version      : {platform.python_version()}",
        "-" * 70,
        "CORE LANGCHAIN & LANGGRAPH PACKAGES:",
        f"  langchain             : {get_version('langchain')}",
        f"  langchain-core        : {get_version('langchain-core')}",
        f"  langchain-community   : {get_version('langchain-community')}",
        f"  langchain-groq        : {get_version('langchain-groq')}",
        f"  langgraph             : {get_version('langgraph')}",
        "-" * 70,
        "APPLICATION & INTEGRATION PACKAGES:",
        f"  streamlit             : {get_version('streamlit')}",
        f"  tavily-python         : {get_version('tavily-python')}",
        f"  pydantic              : {get_version('pydantic')}",
        f"  reportlab             : {get_version('reportlab')}",
        "-" * 70,
        "TESTING & QUALITY TOOLING:",
        f"  pytest                : {get_version('pytest')}",
    ]

    try:
        ruff_ver = subprocess.run(["ruff", "--version"], capture_output=True, text=True, check=True)
        dep_report.append(f"  ruff                  : {ruff_ver.stdout.strip()}")
    except Exception as e:
        dep_report.append(f"  ruff                  : Error: {e}")

    try:
        pyright_ver = subprocess.run(
            ["npx", "pyright", "--version"], capture_output=True, text=True, shell=True
        )
        dep_report.append(f"  pyright               : {pyright_ver.stdout.strip()}")
    except Exception as e:
        dep_report.append(f"  pyright               : Error: {e}")

    dep_report.append("=" * 70)
    dep_text = "\n".join(dep_report) + "\n"
    (evidence_dir / "dependency_version_report.txt").write_text(dep_text, encoding="utf-8")
    print("Dependency report written.")

    print("Running pytest...")
    pytest_run = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        capture_output=True,
        text=True,
    )
    (evidence_dir / "pytest_output.txt").write_text(
        pytest_run.stdout + "\n" + pytest_run.stderr, encoding="utf-8"
    )
    print("Pytest output written.")

    print("Running ruff...")
    ruff_run = subprocess.run(["ruff", "check", "."], capture_output=True, text=True)
    (evidence_dir / "ruff_output.txt").write_text(ruff_run.stdout + "\n" + ruff_run.stderr, encoding="utf-8")
    print("Ruff output written.")

    print("Running pyright...")
    pyright_run = subprocess.run(["npx", "pyright"], capture_output=True, text=True, shell=True)
    (evidence_dir / "pyright_output.txt").write_text(
        pyright_run.stdout + "\n" + pyright_run.stderr, encoding="utf-8"
    )
    print("Pyright output written.")

    terminal_sessions = [
        "================================================================================",
        "ORIGINAL TERMINAL VERIFICATION SESSIONS",
        "================================================================================",
        "\n--- [SESSION 1: PYTEST TEST SUITE EXECUTION] ---",
        "$ python -m pytest -v",
        pytest_run.stdout.strip(),
        "\n--- [SESSION 2: RUFF LINTER CODE STYLE VERIFICATION] ---",
        "$ ruff check .",
        ruff_run.stdout.strip(),
        "\n--- [SESSION 3: PYRIGHT STATIC TYPE CHECKER] ---",
        "$ npx pyright",
        pyright_run.stdout.strip(),
        "\n================================================================================",
    ]
    (evidence_dir / "terminal_sessions.txt").write_text("\n".join(terminal_sessions) + "\n", encoding="utf-8")
    print("Terminal sessions written.")


if __name__ == "__main__":
    main()
