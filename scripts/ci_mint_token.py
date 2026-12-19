"""CI: exchange GitLab's OIDC token (env PYPI_ID_TOKEN) for a short-lived PyPI upload token, printed to stdout.

Usage: ci_mint_token.py [https://pypi.org | https://test.pypi.org]
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    index = (sys.argv[1] if len(sys.argv) > 1 else "https://pypi.org").rstrip("/")
    oidc = os.environ.get("PYPI_ID_TOKEN")
    if not oidc:
        print("PYPI_ID_TOKEN is not set (add id_tokens: PYPI_ID_TOKEN: aud: pypi to the job)", file=sys.stderr)
        return 1
    req = urllib.request.Request(f"{index}/_/oidc/mint-token", data=json.dumps({"token": oidc}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            token = json.load(res).get("token")
    except urllib.error.HTTPError as exc:
        print(f"PyPI refused the token exchange: HTTP {exc.code} {exc.read().decode(errors='replace')}",
              file=sys.stderr)
        return 1
    if not token:
        print("PyPI returned no token", file=sys.stderr)
        return 1
    print(token)
    return 0


if __name__ == "__main__":
    sys.exit(main())
