"""Local preview server that serves .svg files with the exact headers GitHub's
raw host sends (checked 2026-12-11), so embedded fonts and CSS animations are
tested under the same Content-Security-Policy they will meet on github.com."""
import functools
import http.server
import sys
from pathlib import Path

GITHUB_RAW_SVG = {
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; sandbox",
    "X-Content-Type-Options": "nosniff",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        if self.path.split("?")[0].endswith(".svg"):
            for k, v in GITHUB_RAW_SVG.items():
                self.send_header(k, v)
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(root))).serve_forever()
