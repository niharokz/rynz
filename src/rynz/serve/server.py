"""`rynz serve`: a local preview with clean URLs that rebuilds when files change. No JavaScript is injected."""

from __future__ import annotations

import functools
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from rynz import log
from rynz.build.pipeline import Builder, report
from rynz.errors import BuildError, RynzError
from rynz.serve.hosts import addresses, is_public
from rynz.serve.watcher import Watcher


class CleanURLHandler(SimpleHTTPRequestHandler):
    """Serves /notes from notes.html and /notes/ from notes/index.html, like most static hosts."""

    def translate_path(self, path: str) -> str:
        fs = Path(super().translate_path(path))
        if not fs.exists() and fs.with_name(fs.name + ".html").is_file():
            return str(fs.with_name(fs.name + ".html"))
        return str(fs)

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        page = Path(str(self.directory)) / "404.html"
        if code == 404 and page.is_file():
            body = page.read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().send_error(code, message, explain)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, format: str, *args: Any) -> None:
        log.debug(format % args)


def rebuild(builder: Builder) -> bool:
    try:
        report(builder.build())
        return True
    except BuildError as exc:
        for err in exc.errors:
            log.error(str(err))
    except RynzError as exc:
        log.error(str(exc))
    return False


def make_server(out: Path, host: str, port: int) -> ThreadingHTTPServer:
    handler = functools.partial(CleanURLHandler, directory=str(out))
    return ThreadingHTTPServer((host, port), handler)


def serve(root: Path, host: str, port: int, drafts: bool = True, watch: bool = True, open_browser: bool = False,
          interval: float = 1.0) -> None:
    builder = Builder(root, drafts=drafts, incremental=True)
    rebuild(builder)
    from rynz.config import load

    cfg = load(root)
    out = cfg.folder("output")
    out.mkdir(parents=True, exist_ok=True)
    httpd = make_server(out, host, port)
    port = httpd.server_address[1]
    if is_public(host):
        log.warn(f"serving on {host}: anyone on your network (or VPN, e.g. Tailscale) can open this site")
        for addr in addresses():
            log.info(f"  http://{addr}:{port}")
    log.ok(f"serving http://{'127.0.0.1' if is_public(host) else host}:{port}  "
           f"(drafts {'shown' if drafts else 'hidden'}; refresh after a rebuild; Ctrl+C stops)")
    stop = threading.Event()
    if watch:
        watcher = Watcher(cfg.root, skip=[out, cfg.root / ".rynz"])
        threading.Thread(target=watcher.loop, args=(lambda: rebuild(builder), stop, interval), daemon=True).start()
    if open_browser:
        webbrowser.open(f"http://127.0.0.1:{port}/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log.info("stopped")
    finally:
        stop.set()
        httpd.server_close()
