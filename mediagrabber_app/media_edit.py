"""Retouches d'un fichier reçu : sous-titres, chapitres, miniature, volume, titre et artiste. Un échec laisse le fichier intact."""

import os
import re
import subprocess
import tempfile
from io import BytesIO

from .paths import FFMPEG_EXE, NO_WINDOW

TAGGED = (".mp3", ".m4a")       # chansons dont on sait changer le titre, l'artiste et la pochette
_LOUDNESS = -14.0               # volume visé, en LUFS : celui des sites de musique
_ENCODERS = {".mp3": ["-c:a", "libmp3lame", "-b:a", "320k"], ".m4a": ["-c:a", "aac", "-b:a", "256k"]}


def _ffmpeg(*args):
    r = subprocess.run([FFMPEG_EXE, "-hide_banner", "-nostdin", "-nostats", "-y", *args], capture_output=True, **NO_WINDOW)
    text = r.stderr.decode("utf-8", "replace")
    if r.returncode: raise OSError((text.strip().splitlines() or ["ffmpeg"])[-1])
    return text


def _rewrite(path, *args):
    """Refait le fichier à côté, puis prend sa place seulement si tout s'est bien passé."""
    stem, ext = os.path.splitext(path); new = f"{stem}.mg{ext}"
    try:
        _ffmpeg(*args, new); os.replace(new, path)
    finally:
        if os.path.exists(new): os.remove(new)


# ── Vidéo ────────────────────────────────────────────────────────────────────

def _chapter_file(chapters):
    safe = lambda s: re.sub(r"([=;#\\\n])", r"\\\1", str(s or ""))
    return ";FFMETADATA1\n" + "".join(
        f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(c['start_time'] * 1000)}\nEND={int(c['end_time'] * 1000)}\ntitle={safe(c.get('title'))}\n"
        for c in chapters if c.get("start_time") is not None and c.get("end_time") is not None)


def _seconds(s): return sum(float(n) * k for n, k in zip(s.replace(",", ".").split(":"), (3600, 60, 1)))


def _stamp(s):
    ms = round(s * 1000); return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def _read_cues(sub):
    """[(début, fin, [lignes])], quel que soit le format du fichier."""
    fd, out = tempfile.mkstemp(".srt", "mg_"); os.close(fd)
    try:
        _ffmpeg("-i", sub, out)
        with open(out, encoding="utf-8") as f: text = f.read()
    finally:
        os.remove(out)
    marks = list(re.finditer(r"^\d+\n([\d:,]+) --> ([\d:,]+).*\n", text, re.M)); ends = [m.start() for m in marks[1:]] + [len(text)]
    return [(_seconds(m[1]), _seconds(m[2]), [l.strip() for l in text[m.end():end].splitlines() if l.strip()]) for m, end in zip(marks, ends)]


def _unrolled(cues):
    """Les sous-titres automatiques de YouTube défilent : chaque ligne y est écrite deux ou trois fois. Une seule suffit."""
    flashes = sum(z - a <= 0.02 for a, z, _ in cues)
    if flashes < len(cues) / 4: return cues
    out, before = [], []
    for a, z, lines in cues:
        new = lines[1:] if before and lines and lines[0] == before[-1] else lines
        if lines: before = lines
        if new and z - a > 0.02: out.append((a, z, new))
    return out


def _tidy_subtitles(sub, clip):
    """Fichier à mettre dans la vidéo : lignes répétées retirées et, pour un extrait, seulement ses sous-titres, à partir de zéro."""
    cues = _unrolled(_read_cues(sub))
    if clip:
        start, end = clip; last = end - start if end is not None else float("inf")
        cues = [(max(a - start, 0), min(z - start, last), l) for a, z, l in cues if z > start and a - start < last]
    if not cues: return None
    fd, out = tempfile.mkstemp(".srt", "mg_")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.writelines(f"{n}\n{_stamp(a)} --> {_stamp(z)}\n" + "\n".join(l) + "\n\n" for n, (a, z, l) in enumerate(cues, 1))
    return out


def put_inside(path, subtitles=(), chapters=None, clip=None):
    """subtitles : [(langue sur 3 lettres, fichier)]. clip : (début, fin) d'un extrait. MP4 seulement."""
    args, maps, extra, made = ["-i", path], ["-map", "0:v", "-map", "0:a?"], None, []
    try:
        for lang, sub in subtitles: made.append((lang, _tidy_subtitles(sub, clip)))
        subtitles = [m for m in made if m[1]]
        if not subtitles and not chapters: return           # personne ne parle dans cet extrait
        for n, (lang, sub) in enumerate(subtitles, 1):
            args += ["-i", sub]; maps += ["-map", f"{n}:s:0", f"-metadata:s:s:{n - 1}", f"language={lang}"]
        if chapters:
            fd, extra = tempfile.mkstemp(".txt", "mg_")
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f: f.write(_chapter_file(chapters))
            args += ["-f", "ffmetadata", "-i", extra]; maps += ["-map_chapters", str(len(subtitles) + 1)]
        _rewrite(path, *args, *maps, "-map_metadata", "0", "-c", "copy", "-c:s", "mov_text", "-movflags", "+faststart")
    finally:
        for p in [extra, *(m[1] for m in made)]:
            if p: os.remove(p)


def as_jpeg(raw, side=1280):
    from PIL import Image
    with Image.open(BytesIO(raw)) as im:
        im = im.convert("RGB"); im.thumbnail((side, side), Image.LANCZOS)
        buf = BytesIO(); im.save(buf, "JPEG", quality=88)
    return buf.getvalue()


def put_cover(path, jpeg):
    """Miniature dans un MP4 ou un M4A, sans refaire le fichier."""
    from mutagen.mp4 import MP4, MP4Cover
    f = MP4(path)
    if f.tags is None: f.add_tags()
    f.tags["covr"] = [MP4Cover(jpeg, MP4Cover.FORMAT_JPEG)]; f.save()


# ── Volume ───────────────────────────────────────────────────────────────────

def level_filter(path):
    """Le filtre ffmpeg qui amène cette chanson au volume visé, ou None s'il n'y a rien à faire."""
    text = _ffmpeg("-i", path, "-map", "0:a:0", "-af", "ebur128=framelog=quiet", "-f", "null", "-")
    found = re.findall(r"\bI:\s+(-?[\d.]+) LUFS", text)
    if not found or float(found[-1]) < -50: return None         # silence
    gain = max(-20.0, min(12.0, _LOUDNESS - float(found[-1])))
    if abs(gain) < 0.5: return None
    # Une chanson montée ne doit pas saturer : ce qui dépasse est retenu
    return f"volume={gain:.2f}dB" + (",alimiter=limit=0.89:level=disabled" if gain > 0 else "")


def level_file(path):
    """Même volume, pour une chanson déjà dans son format définitif. Infos, pochette et paroles sont gardées."""
    from mutagen.id3 import ID3, ID3NoHeaderError
    ext = os.path.splitext(path)[1].lower()
    if ext not in _ENCODERS or not (af := level_filter(path)): return False
    try: tags = ID3(path) if ext == ".mp3" else None            # ffmpeg perdrait les paroles
    except ID3NoHeaderError: tags = None
    _rewrite(path, "-i", path, "-map", "0:a:0", *(["-map", "0:v?", "-c:v", "copy", "-disposition:v", "attached_pic"] if ext == ".m4a" else []),
             "-map_metadata", "0", *_ENCODERS[ext], "-af", af)
    if tags: tags.save(path, v2_version=3)
    return True


# ── Titre, artiste, pochette ─────────────────────────────────────────────────

def read_tags(path):
    """(titre, artiste, image de la pochette ou None)."""
    if path.lower().endswith(".mp3"):
        from mutagen.id3 import ID3, ID3NoHeaderError
        try: tags = ID3(path)
        except ID3NoHeaderError: return "", "", None
        text = lambda k: ", ".join(map(str, tags[k].text)) if k in tags else ""
        pics = tags.getall("APIC")
        return text("TIT2"), text("TPE1"), pics[0].data if pics else None
    from mutagen.mp4 import MP4
    tags = MP4(path).tags or {}
    pics = tags.get("covr") or []
    return ", ".join(tags.get("\xa9nam") or []), ", ".join(tags.get("\xa9ART") or []), bytes(pics[0]) if pics else None


def write_tags(path, title, artist, jpeg=None):
    """Une case vide efface l'info. Sans nouvelle image, la pochette reste."""
    if path.lower().endswith(".mp3"):
        from mutagen.id3 import APIC, ID3, TIT2, TPE1, ID3NoHeaderError
        try: tags = ID3(path)
        except ID3NoHeaderError: tags = ID3()
        for key, frame, text in (("TIT2", TIT2, title), ("TPE1", TPE1, artist)):
            tags.delall(key)
            if text: tags.add(frame(encoding=1, text=text))
        if jpeg:
            tags.delall("APIC"); tags.add(APIC(encoding=0, mime="image/jpeg", type=3, desc="Cover", data=jpeg))
        tags.save(path, v2_version=3); return
    from mutagen.mp4 import MP4
    f = MP4(path)
    if f.tags is None: f.add_tags()
    for key, text in (("\xa9nam", title), ("\xa9ART", artist)):
        if text: f.tags[key] = [text]
        else: f.tags.pop(key, None)
    f.save()
    if jpeg: put_cover(path, jpeg)
