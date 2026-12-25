"""Photo de la fenêtre des tests."""


def capture(hwnd, path):
    """Photo de notre fenêtre seule, même si une autre passe devant."""
    import ctypes
    from ctypes import wintypes as W
    from PIL import Image
    u, g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
    for f in (u.GetDC, g.CreateCompatibleDC, g.CreateCompatibleBitmap, g.SelectObject): f.restype = ctypes.c_void_p
    p = ctypes.c_void_p; r = W.RECT(); u.GetClientRect(p(hwnd), ctypes.byref(r)); w, h = r.right, r.bottom
    screen = p(u.GetDC(None)); dc = p(g.CreateCompatibleDC(screen)); bmp = p(g.CreateCompatibleBitmap(screen, w, h)); g.SelectObject(dc, bmp)
    u.PrintWindow(p(hwnd), dc, 3)                      # 1 = intérieur seulement, 2 = contenu WebView2 compris
    head = (ctypes.c_uint32 * 10)(40, w, 2 ** 32 - h, 1 | 32 << 16); buf = ctypes.create_string_buffer(w * h * 4)
    g.GetDIBits(dc, bmp, 0, h, buf, head, 0); g.DeleteObject(bmp); g.DeleteDC(dc); u.ReleaseDC(None, screen)
    Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1).save(path)
