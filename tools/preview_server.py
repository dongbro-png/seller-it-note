# -*- coding: utf-8 -*-
"""로컬 미리보기: http://127.0.0.1:8765/seller-it-note/ 로 docs/ 를 보여 준다."""
import http.server, os, sys
from pathlib import Path
DOCS = Path(__file__).parent.parent / "docs"
PREFIX = "/seller-it-note"
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = path.split("?", 1)[0].split("#", 1)[0]
        if path.startswith(PREFIX):
            path = path[len(PREFIX):] or "/"
        return str(DOCS / path.lstrip("/"))
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8765), H).serve_forever()
