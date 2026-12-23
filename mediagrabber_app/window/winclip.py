"""Presse-papier Windows (texte)."""

import ctypes
import ctypes.wintypes as W
import time

_u = ctypes.WinDLL("user32", use_last_error=True)
_k = ctypes.WinDLL("kernel32", use_last_error=True)
_u.OpenClipboard.argtypes = [W.HWND]
_u.GetClipboardData.argtypes = [W.UINT]; _u.GetClipboardData.restype = W.HANDLE
_u.SetClipboardData.argtypes = [W.UINT, W.HANDLE]; _u.SetClipboardData.restype = W.HANDLE
_k.GlobalLock.argtypes = [W.HGLOBAL]; _k.GlobalLock.restype = ctypes.c_void_p
_k.GlobalUnlock.argtypes = [W.HGLOBAL]
_k.GlobalSize.argtypes = [W.HGLOBAL]; _k.GlobalSize.restype = ctypes.c_size_t
_k.GlobalAlloc.argtypes = [W.UINT, ctypes.c_size_t]; _k.GlobalAlloc.restype = W.HGLOBAL
_k.GlobalFree.argtypes = [W.HGLOBAL]
_TEXT = 13          # CF_UNICODETEXT
_MAX = 200_000      # un lien n'est jamais plus long : inutile de lire un énorme texte copié


def _open():
    for _ in range(8):      # une autre application peut l'occuper un court instant
        if _u.OpenClipboard(None): return True
        time.sleep(0.02)
    return False


def sequence():
    """Change à chaque copie : permet de surveiller sans rien ouvrir."""
    return _u.GetClipboardSequenceNumber()


def get_text():
    if not _u.IsClipboardFormatAvailable(_TEXT) or not _open():
        return ""
    try:
        h = _u.GetClipboardData(_TEXT)
        p = _k.GlobalLock(h) if h else None
        if not p: return ""
        try:
            n = min(_k.GlobalSize(h) // 2, _MAX)
            return ctypes.wstring_at(p, n).split("\0", 1)[0]
        finally:
            _k.GlobalUnlock(h)
    finally:
        _u.CloseClipboard()


def set_text(text):
    raw = ctypes.create_unicode_buffer(text)
    if not _open(): return False
    try:
        _u.EmptyClipboard()
        h = _k.GlobalAlloc(0x0002, ctypes.sizeof(raw))
        if not h: return False
        ctypes.memmove(_k.GlobalLock(h), raw, ctypes.sizeof(raw)); _k.GlobalUnlock(h)
        if not _u.SetClipboardData(_TEXT, h):
            _k.GlobalFree(h); return False
        return True
    finally:
        _u.CloseClipboard()
