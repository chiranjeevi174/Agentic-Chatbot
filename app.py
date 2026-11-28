import sys

if sys.platform == "win32":
    try:
        reconf_out = getattr(sys.stdout, "reconfigure", None)
        if callable(reconf_out):
            reconf_out(encoding="utf-8")
        reconf_err = getattr(sys.stderr, "reconfigure", None)
        if callable(reconf_err):
            reconf_err(encoding="utf-8")
    except Exception:
        pass

from src.langgraphagenticai.main import load_langgraph_agenticai_app

if __name__ == "__main__":
    load_langgraph_agenticai_app()
