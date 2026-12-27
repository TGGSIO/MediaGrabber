"""
Cadre de la fenêtre : une vraie fenêtre Windows (ombre, coins arrondis, ancrage
sur les bords, redimensionnement), dont seule la barre de titre est retirée.
"""

import ctypes
import ctypes.wintypes as W

_u = ctypes.WinDLL("user32"); _cc = ctypes.WinDLL("comctl32"); _dwm = ctypes.WinDLL("dwmapi")
_LRESULT = ctypes.c_ssize_t
_PROC = ctypes.WINFUNCTYPE(_LRESULT, W.HWND, W.UINT, W.WPARAM, W.LPARAM, ctypes.c_size_t, ctypes.c_size_t)
_set_subclass = _cc[410]; _set_subclass.argtypes = [W.HWND, _PROC, ctypes.c_size_t, ctypes.c_size_t]
_def_subclass = _cc[413]; _def_subclass.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]; _def_subclass.restype = _LRESULT
_u.GetDpiForWindow.argtypes = [W.HWND]; _u.GetSystemMetricsForDpi.argtypes = [ctypes.c_int, W.UINT]
_u.IsZoomed.argtypes = _u.IsIconic.argtypes = _u.SetForegroundWindow.argtypes = [W.HWND]
_u.ShowWindow.argtypes = [W.HWND, ctypes.c_int]
_u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
_u.SetWindowPos.argtypes = [W.HWND, W.HWND] + [ctypes.c_int] * 4 + [W.UINT]
_u.FindWindowExW.argtypes = [W.HWND, W.HWND, W.LPCWSTR, W.LPCWSTR]; _u.FindWindowExW.restype = W.HWND
_u.GetClassNameW.argtypes = [W.HWND, W.LPWSTR, ctypes.c_int]
_u.GetWindowRect.argtypes = [W.HWND, ctypes.POINTER(W.RECT)]
_dwm.DwmSetWindowAttribute.argtypes = [W.HWND, W.DWORD, ctypes.c_void_p, W.DWORD]

_WM_NCCALCSIZE, _WM_SYSCOMMAND, _WM_WINDOWPOSCHANGED = 0x0083, 0x0112, 0x0047
_SC_MAXIMIZE, _SC_RESTORE, _SC_MINIMIZE = 0xF030, 0xF120, 0xF020
_normal = {}    # fenêtre : était-elle à sa taille normale (ni agrandie, ni réduite) ?
_keep = []      # Windows garde l'adresse de la fonction : elle ne doit pas être libérée


def _proc(hwnd, msg, wparam, lparam, _id, _data):
    if msg == _WM_NCCALCSIZE and wparam:
        rect = ctypes.cast(lparam, ctypes.POINTER(W.RECT))[0]
        top = rect.top
        _def_subclass(hwnd, msg, wparam, lparam)     # bords gauche, droit et bas normaux
        if _u.IsZoomed(hwnd):                        # agrandie, une fenêtre dépasse un peu de l'écran
            dpi = _u.GetDpiForWindow(hwnd)
            top += _u.GetSystemMetricsForDpi(33, dpi) + _u.GetSystemMetricsForDpi(92, dpi)
        rect.top = top                               # le haut revient à la page : plus de barre de titre
        return 0
    if msg == _WM_WINDOWPOSCHANGED:
        normal = not _u.IsZoomed(hwnd) and not _u.IsIconic(hwnd)
        back, _normal[hwnd] = normal and not _normal.get(hwnd, True), normal
        if back:
            # WinForms croit que la barre de titre existe et ajoute sa hauteur à chaque
            # retour à la taille normale : on remet la taille choisie par Windows.
            r = W.RECT(); _u.GetWindowRect(hwnd, ctypes.byref(r))
            res = _def_subclass(hwnd, msg, wparam, lparam)
            _u.SetWindowPos(hwnd, None, r.left, r.top, r.right - r.left, r.bottom - r.top, 0x14)
            return res
    return _def_subclass(hwnd, msg, wparam, lparam)


def install(hwnd):
    """À appeler depuis le fil de la fenêtre."""
    cb = _PROC(_proc); _keep.append(cb)
    _set_subclass(hwnd, cb, 1, 0)
    _u.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x37)    # recalcule le cadre sans rien bouger


def set_dark(hwnd, dark):
    v = ctypes.c_int(1 if dark else 0)
    _dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(v), 4)


def is_maximized(hwnd): return bool(_u.IsZoomed(hwnd))
def minimize(hwnd): _u.PostMessageW(hwnd, _WM_SYSCOMMAND, _SC_MINIMIZE, 0)
def toggle_max(hwnd): _u.PostMessageW(hwnd, _WM_SYSCOMMAND, _SC_RESTORE if _u.IsZoomed(hwnd) else _SC_MAXIMIZE, 0)


def bring_front(title):
    """Montre la fenêtre déjà ouverte. Faux si elle n'existe pas."""
    hwnd = None; kind = ctypes.create_unicode_buffer(64)
    while hwnd := _u.FindWindowExW(None, hwnd, None, title):
        _u.GetClassNameW(hwnd, kind, 64)
        if kind.value.startswith("WindowsForms"): break         # et pas un dossier « MediaGrabber » ouvert dans l'explorateur
    if not hwnd: return False
    if _u.IsIconic(hwnd): _u.ShowWindow(hwnd, 9)
    return bool(_u.SetForegroundWindow(hwnd))
