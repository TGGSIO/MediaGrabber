"""Avancement affiché sur l'icône de la barre des tâches (interface ITaskbarList3 de Windows)."""

import ctypes
import threading
import uuid

from ..logs import log

_CLSID, _IID = "{56FDF344-FD6D-11d0-958A-006097C9A090}", "{ea1afb91-9e28-4b86-90e9-9e9f8a5eefaf}"
_NONE, _UNKNOWN, _NORMAL = 0, 1, 2


class Taskbar:
    """Windows veut toujours le même fil pour cet objet : il a le sien, et n'affiche que la dernière valeur reçue."""

    def __init__(self, hwnd):
        self._hwnd = hwnd; self._value = None; self._new = threading.Event(); self.error = 0
        threading.Thread(target=self._work, daemon=True, name="taskbar").start()

    def show(self, value):
        """0 à 1, -1 si l'avancement est inconnu, None pour effacer."""
        if value != self._value:
            self._value = value; self._new.set()

    def _work(self):
        try:
            ole = ctypes.OleDLL("ole32"); ole.CoInitializeEx(None, 2)
            guid = lambda s: (ctypes.c_byte * 16)(*[b - 256 if b > 127 else b for b in uuid.UUID(s).bytes_le])
            obj = ctypes.c_void_p()
            ole.CoCreateInstance(guid(_CLSID), None, 1, guid(_IID), ctypes.byref(obj))
            table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
            hwnd, u64 = ctypes.c_void_p, ctypes.c_ulonglong
            proto = lambda n, *a: ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *a)(table[n])
            proto(3)(obj); progress, state = proto(9, hwnd, u64, u64), proto(10, hwnd, ctypes.c_int)
        except OSError:
            self.error = 1; log.exception("Barre des tâches indisponible"); return
        shown = _NONE
        while True:
            self._new.wait(); self._new.clear(); v = self._value
            want = _NONE if v is None else _UNKNOWN if v < 0 else _NORMAL
            r = 0
            if want != shown: r = state(obj, self._hwnd, want); shown = want
            if want == _NORMAL: r = progress(obj, self._hwnd, int(v * 1000), 1000) or r
            self.error = r
            self._new.wait(.1)          # au plus dix fois par seconde
