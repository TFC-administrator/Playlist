import re
from urllib.parse import parse_qs, urlparse

YOUTUBE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")

def is_valid_video_id(video_id: str) -> bool:
    return bool(video_id and YOUTUBE_ID_RE.fullmatch(video_id))

def extract_video_id(url: str) -> str | None:
    """Extract an 11-character YouTube video id from common URL formats."""
    if not url:
        return None
    raw = url.strip()
    if is_valid_video_id(raw):
        return raw
    parsed = urlparse(raw if "://" in raw else f"https://{raw}")
    host = parsed.netloc.lower().removeprefix("www.")
    path_parts = [p for p in parsed.path.split("/") if p]
    candidate = None
    if host in {"youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            candidate = parse_qs(parsed.query).get("v", [None])[0]
        elif len(path_parts) >= 2 and path_parts[0] in {"shorts", "embed"}:
            candidate = path_parts[1]
    elif host == "youtu.be" and path_parts:
        candidate = path_parts[0]
    return candidate if is_valid_video_id(candidate or "") else None

def build_embed_url(video_ids: list[str]) -> str | None:
    if not video_ids:
        return None
    first, rest = video_ids[0], video_ids[1:]
    url = f"https://www.youtube.com/embed/{first}"
    if rest:
        url += "?playlist=" + ",".join(rest)
    return url

def build_launch_url(video_ids: list[str]) -> str | None:
    if not video_ids:
        return None
    return "https://www.youtube.com/watch_videos?video_ids=" + ",".join(video_ids)
