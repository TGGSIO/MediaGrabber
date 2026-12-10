"""
Partage local par QR code.

Avant : un SimpleHTTPRequestHandler servait TOUT le dossier de destination
(souvent ~/Downloads), avec la liste des fichiers, à tout le réseau.
Maintenant : seuls les fichiers du dernier téléchargement sont accessibles,
derrière un jeton aléatoire dans l'URL, et rien d'autre (pas de listing disque).
"""

import html
import http.server
import mimetypes
import os
import secrets
import shutil
import threading
import urllib.parse

from .utils import get_local_ip


class LocalShare:
    def __init__(self, files):
        self._files = [f for f in files if os.path.isfile(f)]
        self._token = secrets.token_urlsafe(9)
        self._server = None

    @property
    def has_files(self):
        return bool(self._files)

    def start(self):
        """Démarre le serveur et retourne l'URL à encoder dans le QR code."""
        files, token = self._files, self._token

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass

            def do_GET(self):
                parts = urllib.parse.unquote(self.path).strip("/").split("/")
                if not parts or parts[0] != token:
                    return self.send_error(404)
                if len(parts) == 1:
                    return self._index()
                try:
                    path = files[int(parts[1])]
                except (ValueError, IndexError):
                    return self.send_error(404)
                self._send_file(path)

            def _index(self):
                links = "".join(
                    f'<li><a href="/{token}/{i}/{urllib.parse.quote(os.path.basename(p))}">'
                    f'{html.escape(os.path.basename(p))}</a></li>'
                    for i, p in enumerate(files))
                body = ('<!doctype html><meta charset="utf-8">'
                        '<meta name="viewport" content="width=device-width,initial-scale=1">'
                        '<title>MediaGrabber</title>'
                        '<style>body{font-family:sans-serif;padding:16px}li{margin:12px 0;font-size:18px}</style>'
                        f'<h2>MediaGrabber</h2><ul>{links}</ul>').encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _send_file(self, path):
                try:
                    size = os.path.getsize(path)
                    f = open(path, "rb")
                except OSError:
                    return self.send_error(404)
                with f:
                    name = os.path.basename(path)
                    self.send_response(200)
                    self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream")
                    self.send_header("Content-Length", str(size))
                    self.send_header("Content-Disposition",
                                     "attachment; filename*=UTF-8''" + urllib.parse.quote(name))
                    self.end_headers()
                    try:
                        shutil.copyfileobj(f, self.wfile)
                    except (ConnectionError, OSError):
                        pass  # le téléphone a interrompu le transfert

        ip = get_local_ip()
        self._server = http.server.ThreadingHTTPServer((ip, 0), Handler)
        self._server.daemon_threads = True
        port = self._server.server_address[1]
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

        base = f"http://{ip}:{port}/{token}"
        if len(files) == 1:
            return f"{base}/0/{urllib.parse.quote(os.path.basename(files[0]))}"
        return base + "/"

    def stop(self):
        srv, self._server = self._server, None
        if srv:
            srv.shutdown()
            srv.server_close()
