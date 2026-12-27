"""Lecture / écriture JSON et chiffrement des identifiants (Windows DPAPI)."""

import base64
import json
import os
import sys
import tempfile
import time

from .paths import INFO_CACHE, THUMB_DIR


def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f: return json.load(f)
        except (OSError, ValueError): pass
    return default


def typed(data, types):
    """Sans les valeurs d'un type inattendu : un fichier abîmé ou retouché à la main ne doit pas empêcher l'app de s'ouvrir."""
    if not isinstance(data, dict): return {}
    return {k: v for k, v in data.items() if k not in types or isinstance(v, types[k]) and not isinstance(v, bool)}


def save_json(path, data):
    """Écriture atomique : un plantage en pleine écriture ne corrompt plus config/historique."""
    tmp = None
    try:
        d = os.path.dirname(path)
        os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
        # « replace » : un titre coupé au milieu d'un émoji ne s'écrit pas, et faisait échouer le téléchargement
        with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:
            f.write(json.dumps(data, ensure_ascii=False))       # d'un bloc et sans mise en page : trois fois plus rapide sur un long historique
        for wait in (0.05, 0.2, 0):         # un antivirus peut tenir le fichier un court instant
            try: os.replace(tmp, path); return
            except PermissionError: time.sleep(wait)
    except OSError:
        pass
    if tmp:
        try: os.remove(tmp)
        except OSError: pass


def get_cache_size_kb():
    total = 0
    try:
        for f in os.listdir(THUMB_DIR): total += os.path.getsize(os.path.join(THUMB_DIR, f))
    except OSError: pass
    if os.path.exists(INFO_CACHE): total += os.path.getsize(INFO_CACHE)
    return total / 1024


# ── Identifiants (cookie ARL Deezer, secret Spotify) ─────────────────────────
# Chiffrés avec DPAPI : seul le compte Windows qui les a enregistrés peut les
# relire. Copier config.json sur un autre PC ne donne donc plus accès au compte.

if sys.platform == "win32":
    import ctypes
    import ctypes.wintypes as _wt

    class _Blob(ctypes.Structure):
        _fields_ = [("cbData", _wt.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    _CRYPTPROTECT_UI_FORBIDDEN = 0x01

    def _dpapi(data: bytes, encrypt: bool) -> bytes:
        buf = ctypes.create_string_buffer(data, len(data))
        blob_in = _Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
        blob_out = _Blob()
        fn = ctypes.windll.crypt32.CryptProtectData if encrypt else ctypes.windll.crypt32.CryptUnprotectData
        if not fn(ctypes.byref(blob_in), None, None, None, None,
                  _CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(blob_out)):
            raise OSError("DPAPI a échoué")
        try:
            return ctypes.string_at(blob_out.pbData, blob_out.cbData)
        finally:
            ctypes.windll.kernel32.LocalFree(ctypes.cast(blob_out.pbData, ctypes.c_void_p))


def protect(text: str) -> str:
    if not text:
        return ""
    if sys.platform != "win32":
        return "plain:" + text
    return "dpapi:" + base64.b64encode(_dpapi(text.encode("utf-8"), True)).decode("ascii")


def unprotect(value: str) -> str:
    if not value:
        return ""
    if value.startswith("plain:"):
        return value[6:]
    if value.startswith("dpapi:"):
        try:
            return _dpapi(base64.b64decode(value[6:]), False).decode("utf-8")
        except (OSError, ValueError, NameError):
            return ""   # autre compte Windows / donnée corrompue -> à ressaisir
    return value        # ancienne config en clair (migrée au prochain enregistrement)


def is_protected(value: str) -> bool:
    return not value or value.startswith(("dpapi:", "plain:"))
