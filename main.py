"""Compatibility entry point: `python main.py` still works.

Prefer `python -m rhythmscope` or the installed `rhythmscope` command.
"""

import sys

from rhythmscope.cli import main

if __name__ == "__main__":
    sys.exit(main())
