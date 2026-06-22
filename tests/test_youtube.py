from app.youtube import build_embed_url, build_launch_url, extract_video_id


def test_extract_common_youtube_urls():
    video_id = "GMUDkNHZRvY"
    assert extract_video_id(f"https://www.youtube.com/watch?v={video_id}") == video_id
    assert extract_video_id(f"https://youtu.be/{video_id}") == video_id
    assert extract_video_id(f"https://www.youtube.com/shorts/{video_id}") == video_id
    assert extract_video_id(f"https://www.youtube.com/embed/{video_id}") == video_id


def test_rejects_invalid_ids():
    assert extract_video_id("https://youtu.be/too-short") is None
    assert extract_video_id("https://youtu.be/invalid!!!!") is None


def test_build_urls():
    ids = ["GMUDkNHZRvY", "kwgbkyyp9oo", "iYGow6UL2es"]
    assert build_embed_url(ids) == "https://www.youtube.com/embed/GMUDkNHZRvY?playlist=kwgbkyyp9oo,iYGow6UL2es"
    assert build_launch_url(ids) == "https://www.youtube.com/watch_videos?video_ids=GMUDkNHZRvY,kwgbkyyp9oo,iYGow6UL2es"
