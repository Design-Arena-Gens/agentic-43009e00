import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from app.server import app, handler  # noqa: E402,F401


__all__ = ["app", "handler"]
