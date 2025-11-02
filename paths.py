from pathlib import Path
import sys, os

ROOT = Path(__file__).parent

def _in_web() -> bool:
    # pygbag sets sys.platform to 'emscripten'
    # also PYGBAG=1 is sometimes present during build
    return sys.platform == "emscripten" or os.environ.get("PYGBAG") == "1"

def asset(*parts: str) -> str:
    """
    Desktop: return absolute path next to the project root.
    Web (pygbag): return POSIX relative path inside the APK, e.g. 'images/foo.png'.
    """
    rel = "/".join(parts)
    if _in_web():
        return rel
    return str((ROOT / rel).resolve())
