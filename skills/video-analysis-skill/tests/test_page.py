import json

import vas


def test_extracts_public_direct_links_in_order():
    html = """
    <base href="/media/">
    <video src="one.mp4"><source src="//cdn.example/two.webm"></video>
    <a href="three.m3u8?x=1&amp;y=2">Video</a>
    <meta property="og:video:secure_url" content="https://video.example/stream">
    <video src="file:///private.mp4"></video>
    <a href="one.mp4#fragment">Duplicate</a>
    <video src="https://secret@example.org/a.mp4"></video>
    """
    assert vas.parse_page_videos(html, "https://example.org/awards/12") == [
        "https://example.org/media/one.mp4", "https://cdn.example/two.webm",
        "https://example.org/media/three.m3u8?x=1&y=2", "https://video.example/stream",
    ]


def test_fallback_fans_out_and_reuses_index(tmp_path, monkeypatch):
    visits = []
    page = "https://example.com/award"
    links = ["https://example.com/a.mp4", "https://example.com/b.mp4"]
    results = [False, True]
    def run(job):
        visits.append(job.value)
        if job.value == page:
            job.state["steps"]["fetch"] = {"reason": "ERROR: Unsupported URL"}
            return False
        return results[links.index(job.value)]
    monkeypatch.setattr(vas, "ffmpeg_ready", lambda: True)
    monkeypatch.setattr(vas.Job, "run", run)
    monkeypatch.setattr(vas, "public_http_url", lambda url: True)
    monkeypatch.setattr(vas, "discover_page_videos", lambda url: links)
    args = ["all", page, "--output", str(tmp_path)]
    assert vas.main(args) == 1
    assert visits == [page, *links]
    results[0] = True
    assert vas.main(args) == 0
    result = json.loads((vas.out_for(page, tmp_path) / "status.json").read_text())
    assert result["steps"]["fetch"]["video_folders"] == [vas.out_for(link, tmp_path).name for link in links]
    visits.clear()
    assert vas.main(args) == 0
    assert visits == links


def test_no_media_emits_helpful_hint(tmp_path, monkeypatch, capsys):
    def run(job):
        job.state["steps"]["fetch"] = {"reason": "ERROR: Unsupported URL"}
        return False
    monkeypatch.setattr(vas.Job, "run", run)
    monkeypatch.setattr(vas, "discover_page_videos", lambda url: [])
    assert vas.main(["fetch", "https://example.org/empty", "--out", str(tmp_path)]) == 1
    assert vas.NO_PAGE_VIDEO in capsys.readouterr().err


def test_awards_public_player_buttons_are_domain_scoped():
    html = """
    <button class="btn-view" data-type="mp4" data-name="2026/w10/w10.mp4">A</button>
    <button class="btn-view" data-type="mp4" data-name="2026/w10/w10-1.mp4">B</button>
    <button class="btn-view" data-type="pptx" data-name="2026/w10/w10.pptx">Not video</button>
    """
    prefix = "https://adawards.ad.co.kr/data/entry/file/"
    assert vas.parse_page_videos(html, "https://adawards.ad.co.kr/annual/winners/10") == [
        prefix + "2026/w10/w10.mp4", prefix + "2026/w10/w10-1.mp4",
    ]
    assert vas.parse_page_videos(html, "https://example.org/annual/winners/10") == []


def test_awards_public_metadata_only_video_and_matching_page():
    meta = {"awardWinner": {"oid": 10, "openFiles": [
        {"path": "2026/w10", "name": "w10", "fileExtension": "mp4", "fileFormat": "video/mp4"},
        {"path": "2026/w10", "name": "w10-1", "fileExtension": "mp4", "fileFormat": "video/mp4"},
        {"path": "2026/w10", "name": "w10", "fileExtension": "m4a", "fileFormat": "audio/mp4"},
    ]}}
    raw = json.dumps(meta).encode()
    domain = "https://adawards.ad.co.kr"
    assert vas.award_json_links(raw, domain + "/annual/winners/10") == [
        domain + "/data/entry/file/2026/w10/w10.mp4",
        domain + "/data/entry/file/2026/w10/w10-1.mp4",
    ]
    assert vas.award_json_links(raw, domain + "/annual/winners/20") == []
