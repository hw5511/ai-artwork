"""SBS-209: sessions 4-6 keep the session and part JSON structure used by the other sessions."""
import json
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
SESSIONS = WEB / "src/content/sessions/artwork"
PARTS = WEB / "src/content/parts"
TEMPLATES = {"screen", "compare", "table", "illustration"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_step04_06_parse():
    seen = set()
    for step in (4, 5, 6):
        s = load(SESSIONS / f"step{step:02d}.json")
        assert s["step"] == step
        for key in ("title", "hours", "goal", "practice"):
            assert isinstance(s[key], str) and s[key].strip(), (step, key)
        assert s["topics"] and all(isinstance(t, str) for t in s["topics"])
        assert s["parts"], step
        for pid in s["parts"]:
            assert pid not in seen, f"part reused {pid}"
            seen.add(pid)
            part = load(PARTS / f"{pid}.json")
            assert part["id"] == pid
            assert part["title"].strip() and part.get("summary", "").strip(), pid
            assert part.get("cover") is not False, f"{pid}: teaching part must keep its cover"
            assert part["slides"], pid
            for slide in part["slides"]:
                assert slide["id"].startswith(pid + "-"), slide["id"]
                assert slide["template"] in TEMPLATES, slide["id"]
                assert len(slide.get("notes", [])) <= 4, slide["id"]
                for item in slide.get("action", {}).get("items", []):
                    assert item["kind"] in {"copy", "link", "download"}, slide["id"]
