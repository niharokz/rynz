"""CI guard: refuse to publish when the git tag doesn't match rynz.__version__. Usage: ci_check_tag.py v2.1.0"""

from __future__ import annotations

import re
import sys
from pathlib import Path

INIT = Path(__file__).resolve().parent.parent / "src" / "rynz" / "__init__.py"


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: ci_check_tag.py <tag>")
        return 2
    tag = sys.argv[1]
    match = re.search(r'__version__ = "([^"]+)"', INIT.read_text(encoding="utf-8"))
    version = match.group(1) if match else ""
    if tag != f"v{version}":
        print(f"tag {tag} does not match version {version} in src/rynz/__init__.py — not publishing")
        return 1
    print(f"tag {tag} matches version {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
