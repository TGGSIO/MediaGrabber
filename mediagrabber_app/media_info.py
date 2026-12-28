"""Qualités réellement disponibles, estimation de taille, temps d'extrait."""

import re

from .i18n import FORMATS_DATA

# Hauteur max de chaque format vidéo (None = meilleure qualité)
_HEIGHT_LIMIT = {"fmt_mp4_best": None, "fmt_mp4_1440": 1440, "fmt_mp4_1080": 1080, "fmt_mp4_720": 720, "fmt_mp4_480": 480}
# Débit des formats audio convertis (bits/s), pour estimer la taille
_AUDIO_BPS = {"fmt_mp3_320": 320_000, "fmt_mp3_192": 192_000, "fmt_wav": 1_411_200}


def _family(vcodec):
    v = (vcodec or "").lower()
    if v.startswith("av01"): return "av01"
    if v.startswith(("vp9", "vp09")): return "vp9"
    if v.startswith(("avc", "h264")): return "avc"
    return v[:4]


def _size(f, duration, formats=()):
    s = f.get("filesize") or f.get("filesize_approx")
    if s:
        return int(s)
    # Flux HLS (m3u8) : YouTube ne donne pas la taille, seulement un débit MAX
    # (souvent 1,5 à 4x le débit réel -> "2 Go" annoncés pour 460 Mo réels).
    # Mesuré : un HLS vp9 1440p fait 130 Mo pour 131 Mo en version classique.
    # On prend donc la taille de la version classique, même résolution et même codec.
    if f.get("height") and formats:
        same = [g for g in formats if g is not f and g.get("height") == f["height"]
                and g.get("vcodec") not in (None, "none") and (g.get("filesize") or g.get("filesize_approx"))]
        pool = [g for g in same if _family(g.get("vcodec")) == _family(f.get("vcodec"))] or same
        if pool:
            return int(min(g.get("filesize") or g.get("filesize_approx") for g in pool))
    if duration and f.get("tbr") and not str(f.get("protocol", "")).startswith("m3u8"):
        return int(f["tbr"] * 1000 / 8 * duration)
    return 0   # inconnu : affiché "?" plutôt qu'un chiffre faux


# « Compatible partout » : l'image et le son que lisent les iPhone, les télés et les appareils anciens
_IMAGE, _SOUND = "(?i)^(avc|h264)", "(?i)^(mp4a|aac|mp3)"


def easy_first(selector):
    """Même choix, mais seulement ce qui se lit partout : image et son, puis au moins l'image. À faire suivre du choix habituel."""
    ways = selector.split("/")
    # Le dernier recours, sans limite de hauteur, donnerait plus grand que demandé
    ways = [w for w in ways if "[height" in w] or ways
    def only(way, sound):
        parts = []
        for p in way.split("+"):
            alone = p.startswith("ba")
            parts.append(p + ("" if alone else f"[vcodec~='{_IMAGE}']") + (f"[acodec~='{_SOUND}']" if sound and (alone or p[:2] in ("b", "b[")) else ""))
        return "+".join(parts)
    return "/".join(only(w, sound) for sound in (True, False) for w in ways)


def format_for(fmt, everywhere=False):
    """Ce qu'on demande à yt-dlp. everywhere : un format lu partout d'abord, s'il existe."""
    f = fmt["format"]
    return f if fmt.get("audio_only") or not everywhere else f"{easy_first(f)}/{f}"


def reads_everywhere(info):
    """Faux seulement si on est sûr que non : beaucoup de sites ne disent rien."""
    known = lambda c: c not in (None, "none", "unknown")
    return all((not known(p.get("vcodec")) or re.search(_IMAGE, p["vcodec"])) and (not known(p.get("acodec")) or re.search(_SOUND, p["acodec"]))
               for p in info.get("requested_formats") or [info])


def _selected(ydl, info, everywhere=False):
    """
    Pour chaque format vidéo du menu, le format EXACT que yt-dlp choisira
    (même sélecteur que le téléchargement) : {clé: [hauteur, taille]}.
    """
    fmts = info.get("formats") or []
    dur = info.get("duration") or 0
    ctx = {"formats": fmts,
           "has_merged_format": any("none" not in (f.get("acodec"), f.get("vcodec")) for f in fmts),
           "incomplete_formats": (all(f.get("vcodec") == "none" for f in fmts)
                                  or all(f.get("acodec") == "none" for f in fmts))}
    out = {}
    for key, data in FORMATS_DATA.items():
        if data.get("audio_only"):
            continue
        try:
            chosen = next(iter(ydl.build_format_selector(format_for(data, everywhere))(ctx)), None)
        except Exception:
            chosen = None
        if chosen:
            parts = chosen.get("requested_formats") or [chosen]
            out[key] = [chosen.get("height") or max((p.get("height") or 0) for p in parts),
                        sum(_size(p, dur, fmts) for p in parts)]
    return out


def quality_summary(info, ydl=None):
    """
    Résumé compact (stockable en cache JSON) des qualités d'une vidéo :
    {"h": [[hauteur, taille_octets], ...] du meilleur au moins bon, "a": taille_audio, "d": durée,
     "sel": {clé_format: [hauteur, taille]} si ydl est fourni (choix exact de yt-dlp), "easy": pareil avec « Compatible partout »}
    """
    fmts = info.get("formats") or []
    dur = info.get("duration") or 0
    audio = [f for f in fmts if f.get("vcodec") in (None, "none") and f.get("acodec") not in (None, "none")]
    best_audio = max((_size(f, dur, fmts) for f in audio), default=0)
    by_h = {}
    for f in fmts:
        h = f.get("height")
        if not h or f.get("vcodec") in (None, "none"):
            continue
        s = _size(f, dur, fmts)
        if f.get("acodec") in (None, "none"):
            s += best_audio   # flux vidéo seul : yt-dlp y ajoutera la meilleure piste audio
        by_h[h] = max(by_h.get(h, 0), s)
    q = {"h": [[h, by_h[h]] for h in sorted(by_h, reverse=True)], "a": best_audio, "d": dur}
    if ydl is not None:
        q["sel"] = _selected(ydl, info); q["easy"] = _selected(ydl, info, True)
    return q


def fmt_size(n, lang="FR"):
    if not n: return "?"
    mb, gb = ("Mo", "Go") if lang == "FR" else ("MB", "GB")
    return f"{n / 1024 ** 3:.1f} {gb}" if n >= 1024 ** 3 else f"{n / 1024 ** 2:.0f} {mb}"


def space_needed(info, fmt, clip=None):
    """
    Place à prévoir sur le disque pour cette vidéo, en octets (0 si le site ne donne pas de taille). L'image et le son arrivent
    dans deux fichiers, réunis ensuite dans un troisième : pendant un instant, tout est là deux fois.
    """
    parts, dur = info.get("requested_formats") or [info], info.get("duration") or 0
    size = sum(p.get("filesize") or p.get("filesize_approx") or (p.get("tbr") or 0) * 125 * dur for p in parts)
    if not size: return 0
    if fmt.get("audio_only"): need = size + dur * (176_400 if fmt["ext"] == "wav" else 40_000)
    else: need = size * (2 if len(parts) > 1 else 1)
    if clip and dur: need *= max(0, min(clip[1] if clip[1] is not None else dur, dur) - clip[0]) / dur
    return int(need)


def available_text(q):
    """'1080p · 720p · 480p …' (6 meilleures)."""
    return " · ".join(f"{h}p" for h, _ in q.get("h", [])[:6]) or "?"


def estimate(q, fmt_key, everywhere=False):
    """
    (résolution_obtenue, taille, résolution_demandée_ou_None).
    résolution_demandée est renseignée quand elle n'est PAS disponible (on obtiendra moins).
    """
    data = FORMATS_DATA[fmt_key]
    if data.get("audio_only"):
        bps = _AUDIO_BPS.get(fmt_key)
        size = int(q.get("d", 0) * bps / 8) if bps else q.get("a", 0)
        return None, size, None
    limit = _HEIGHT_LIMIT.get(fmt_key)
    sel = everywhere and q.get("easy") or q.get("sel", {})
    if fmt_key in sel:
        h, s = sel[fmt_key]
    else:
        avail = [(h, s) for h, s in q.get("h", []) if limit is None or h <= limit]
        if not avail:
            return None, 0, None
        h, s = avail[0]
    wanted = f"{limit}p" if limit and h < limit else None
    return f"{h}p", s, wanted


def parse_time(text):
    """'80' / '1:20' / '1:02:03' / '1m20' -> secondes (float). '' -> None. Lève ValueError."""
    t = (text or "").strip().lower().replace(",", ".")
    if not t:
        return None
    m = re.fullmatch(r"(?:(\d+)h)?\s*(?:(\d+)m(?:in)?)?\s*(?:(\d+(?:\.\d+)?)s?)?", t)
    if m and any(m.groups()) and not re.fullmatch(r"\d+(?:\.\d+)?", t):
        h, mi, s = m.groups()
        return int(h or 0) * 3600 + int(mi or 0) * 60 + float(s or 0)
    parts = t.split(":")
    if not 1 <= len(parts) <= 3 or not all(re.fullmatch(r"\d+(?:\.\d+)?", p) for p in parts):
        raise ValueError(text)
    secs = 0.0
    for p in parts:
        secs = secs * 60 + float(p)
    return secs


def fmt_time(secs, sep=":"):
    """83 -> '1:23' ; 3723 -> '1:02:03'. sep='.' pour un nom de fichier (':' interdit sous Windows)."""
    secs = int(round(secs))
    h, rem = divmod(secs, 3600); m, s = divmod(rem, 60)
    return f"{h}{sep}{m:02d}{sep}{s:02d}" if h else f"{m}{sep}{s:02d}"
