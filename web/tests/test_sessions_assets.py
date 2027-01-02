"""SBS-209: sessions 4-6 rebuild (winterberry ad finish, short drama + Kling, Blender finish).

Some checks read files outside the repository (the prompt canon, the job REPORT.md). They skip with a reason
when those files are not on this PC, so CI on GitHub does not fail on them.
"""
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parents[1]
REPO = WEB.parent
SESSIONS = WEB / "src/content/sessions/artwork"
PARTS = WEB / "src/content/parts"
CANON = Path(os.environ.get("SBS209_CANON", "E:/wi-data/projects/artwork-s2/session34-prompts-draft.md"))
REPORT = Path(os.environ.get("SBS209_REPORT", str(REPO.parent / "REPORT.md")))
PLAN = REPO / "CHANGES-s209.md"
NEW_PREFIXES = ("art-4w-", "art-5k-", "art-6b-")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def session(step):
    return load(SESSIONS / f"step{step:02d}.json")


def parts_of(step):
    return [load(PARTS / f"{pid}.json") for pid in session(step)["parts"]]


def git(*args):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def media(slide):
    screens = [slide.get("screen")] + [slide.get(k, {}).get("screen") for k in ("left", "right")]
    for sc in filter(None, screens):
        for key in ("src", "poster", "capture"):
            if sc.get(key):
                yield sc[key]
    if slide.get("illustration"):
        yield slide["illustration"]


def local_path(src):
    if src.startswith(("/lectures/images/", "/downloads/")):
        return REPO / src.lstrip("/")
    return WEB / "public" / src.lstrip("/")


def test_all_images_exist():
    # Same plan documents the content gate reads: docs/CAPTURES-sN.md and root CHANGES-*.md.
    docs = sorted((REPO / "docs").glob("CAPTURES-s*.md")) + sorted(REPO.glob("CHANGES*.md"))
    plan = "\n".join(d.read_text(encoding="utf-8") for d in docs)
    missing, planned = [], []
    for step in (4, 5, 6):
        for part in parts_of(step):
            for slide in part["slides"]:
                for src in media(slide):
                    if local_path(src).is_file():
                        continue
                    name = src.rsplit("/", 1)[-1]
                    row = next((ln for ln in plan.splitlines() if name in ln and slide["id"] in ln), None)
                    (planned if row else missing).append(f"{slide['id']}: {src}")
    print("그림 없음 (촬영 예정 문서에 있음):", *planned, sep="\n  ")
    assert not missing, f"missing media not listed in a plan document: {missing}"


def test_toc_matches_parts():
    expected = {
        4: ["art-4w-keyvisual", "art-4w-conti", "art-4w-magi", "art-4w-review", "art-4w-final"],
        5: ["art-5-reference", "art-5-draft", "art-5-sheets", "art-5-queue", "art-6-review", "art-6-repair",
            "art-6-edit", "art-5k-sheets", "art-5k-minimax", "art-5k-kling",
            "art-5k-edit", "art-5-srs"],
        6: ["art-6b-flow", "art-6b-assets", "art-6b-camera", "art-6b-render"],
    }
    used = {}
    for step in range(1, 9):
        for pid in session(step)["parts"]:
            assert pid not in used, f"{pid} in sessions {used.get(pid)} and {step}"
            used[pid] = step
    for step, ids in expected.items():
        assert session(step)["parts"] == ids
    on_disk = {p.stem for p in PARTS.glob("*.json")}
    assert on_disk == set(used), f"orphan or missing parts: {on_disk ^ set(used)}"


def test_no_tmp_files():
    tracked = git("ls-files").splitlines()
    bad = [f for f in tracked if re.search(r"(^|/)(dist|node_modules|tmp|chrome-prof[^/]*)/|\.(log|tmp)$|__pycache__", f)]
    assert not bad, bad
    status = git("status", "--porcelain", "--untracked-files=all").splitlines()
    junk = [s for s in status if re.search(r"web/(dist|public/lectures|public/downloads)/|\.log$", s)]
    assert not junk, junk


def test_other_sessions_unchanged():
    base = git("merge-base", "HEAD", "origin/main").strip()
    changed = set(git("diff", "--name-only", base, "--").splitlines()) | set(git("diff", "--name-only", "HEAD").splitlines())
    for step in (3, 7, 8):
        sf = f"web/src/content/sessions/artwork/step{step:02d}.json"
        assert sf not in changed, sf
        for pid in json.loads(git("show", f"{base}:{sf}"))["parts"]:
            assert f"web/src/content/parts/{pid}.json" not in changed, pid


# Numbers on new slides that are not in the canon document, with where they were measured.
MEASURED = {
    "6": "rehearsal-1228 look/moodboard/shot-06.png, conti/cuts.json 숏 6",
    "10": "rehearsal-1228 look/moodboard/shot-10.png, conti/cuts.json 숏 10",
    "14": "rehearsal-1228 look/moodboard/shot-14.png, conti/cuts.json 숏 14",
    "16": "rehearsal-1228 look/moodboard/shot-16.png, conti/cuts.json 숏 16",
    "19": "rehearsal-1228 conti/boards/shot-19.jpg (손글씨 타이포)",
    "20": "rehearsal-1228 conti/boards/shot-20.jpg (손글씨 타이포)",
    "480": "PR #33 art-6k-kling 프롬프트 원문 (Kling 4.5 480p 초안)",
    # Session 5 animation parts (SBS-240). Balance differences, job times and ffprobe values are in the SBS-234 rehearsal record.
    "21": "SBS-232 시트 2장 잔액 차 21 · SBS-234 키샷 2장 11 + 10",
    "168": "SBS-234 MiniMax H3 잔액 차 1,953 -> 1,785",
    "163": "SBS-234 Kling 합계 1,163 = 11 + 10 + 201 + 198 + 743 (검사식이 「Kling 1」을 제품명으로 떼고 남은 값)",
    "399": "SBS-234 Kling 초안 2개 201 + 198",
    "743": "SBS-234 Draft to Final 잔액 차 2,696 -> 1,953",
    "400": "SBS-234 MiniMax 지시문의 크레딧 상한",
    "243": "SBS-234 MiniMax 지시문의 프레임 수",
    "1344": "SBS-234 source_minimax.mp4 ffprobe 1344x768",
    "768": "SBS-234 source_minimax.mp4 ffprobe 1344x768",
    "5.75": "SBS-234 MiniMax 눈 컷 시각 (ffmpeg scene 0.25)",
    "7.5": "SBS-234 Kling 낙하 컷 시각 (ffmpeg scene 0.25)",
    "3.5": "SBS-234 Kling 육안 확인 구간 2.0~3.5초",
    "23": "SBS-234 Kling 초안 1 제출 -> 완료 9분 23초",
    "211": "Comfy Cloud 요금 환산 1달러 = 211크레딧 (잔액 8.46달러 = 1,785크레딧)",
    "1,470": "SBS-240 환율 가정 1달러 1,470원",
}


def slide_text(part):
    texts = [part["title"], part.get("summary", "")]
    for s in part["slides"]:
        texts.append(s["title"])
        texts += [n.get("head", "") + " " + (n.get("body") or "") for n in s.get("notes", [])]
        texts += s.get("columns", []) + [c for r in s.get("rows", []) for c in r["cells"]]
    return "\n".join(texts)


def numbers_in(text):
    # Version-like names (Seedream 5.5, Kling 4.5, MAGI-2, GPT-6.2) are product names, not claims.
    text = re.sub(r"[\w./-]+\.(png|jpe?g|mp4|json|html|md|txt|py)\b", "", text)
    text = re.sub(r"(Seedream|Kling|MAGI-|GPT-)\s?\d+(\.\d+)?", "", text)
    return set(re.findall(r"\d+(?:[.,]\d+)?", text))


@pytest.mark.skipif(not CANON.is_file(), reason="prompt canon is only on the HQ PC")
def test_numbers_have_source():
    canon_nums = set(re.findall(r"\d+(?:[.,]\d+)?", CANON.read_text(encoding="utf-8")))
    rows = []
    for step in (4, 5, 6):
        s = session(step)
        meta = "\n".join([s["title"], s["goal"], s["practice"], *s["topics"]])
        found = {(n, "session") for n in numbers_in(meta)}
        for part in parts_of(step):
            if part["id"].startswith(NEW_PREFIXES):
                found |= {(n, part["id"]) for n in numbers_in(slide_text(part))}
        for n, where in sorted(found):
            src = "정본 문서" if n in canon_nums else MEASURED.get(n)
            rows.append((step, where, n, src))
    print("\n".join(f"{st}회차 {w}: {n} <- {src}" for st, w, n, src in rows))
    unsourced = [r for r in rows if not r[3]]
    assert not unsourced, unsourced


@pytest.mark.skipif(not CANON.is_file(), reason="prompt canon is only on the HQ PC")
def test_prompts_match_canon():
    lines = CANON.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")

    def section(prefix):
        i = next(k for k, ln in enumerate(lines) if ln.startswith("### " + prefix))
        body = []
        for ln in lines[i + 1:]:
            if ln.startswith("#"):
                break
            body.append(ln)
        return "\n".join(body).strip("\n")

    expected = {
        "art-4w-keyvisual-1": section("3부 통째 프롬프트 B").split("\n")[-1],
        "art-4w-conti-1": section("4부 통째 프롬프트"),
        "art-4w-magi-1": section("3-40"),
        "art-4w-review-2": section("4-3"),
        "art-4w-review-3": section("4-5"),
        "art-4w-final-1": section("4-8"),
    }
    copies = {}
    for part in parts_of(4):
        for s in part["slides"]:
            for it in s.get("action", {}).get("items", []):
                if it["kind"] == "copy":
                    copies[s["id"]] = it["value"]
    assert copies == expected


def test_build_ok():
    index = WEB / "dist/index.html"
    if not index.is_file():
        pytest.skip("no web/dist: run `npm run build` in web/ first")
    newest = max(p.stat().st_mtime for p in (WEB / "src/content").rglob("*.json"))
    assert index.stat().st_mtime >= newest, "web/dist is older than the content: rebuild"
    built = {p.name for p in (WEB / "dist/shots/s4w").iterdir()}
    assert {"keyvisual.jpg", "moodboard.jpg", "conti-viewer.jpg"} <= built


SCANNER = Path("C:/wi/yuki/.claude/skills/github/secret_scanner.py")


def test_no_secrets():
    text = "\n".join(p.read_text(encoding="utf-8") for step in (4, 5, 6) for p in
                     [SESSIONS / f"step{step:02d}.json"] + [PARTS / f"{pid}.json" for pid in session(step)["parts"]])
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text), "account mail on a slide"
    assert not re.search(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|api[_-]?key\s*[:=])", text, re.I)
    if SCANNER.is_file():
        r = subprocess.run(["python", "-X", "utf8", str(SCANNER), "--repo", str(REPO), "--range", "origin/main..HEAD"],
                           capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stdout + r.stderr


def test_titles_4_5_6():
    assert session(4)["title"] == "4회차 윈터베리 광고 완성"
    t5 = session(5)["title"]
    assert "숏드라마" in t5 and "Kling 4.5" in t5
    assert session(6)["title"] == "6회차 블렌더로 영상 완성"


def test_step06_not_previz():
    s = session(6)
    head = " ".join([s["title"], s["goal"], s["practice"], *s["topics"]])
    assert "프리비즈" not in head
    assert "블렌더" in s["title"] and "완성" in s["title"]


def test_old_titles_gone():
    s4 = json.dumps([session(4)] + parts_of(4), ensure_ascii=False)
    assert "숏드라마" not in s4 and "제품 광고 30초" not in s4
    assert session(6)["title"] != "6회차 Kling 4.5 로 애니메이션 스타일 영상 만들기"
    assert "Kling" not in json.dumps([session(6)] + parts_of(6), ensure_ascii=False)


def report_text():
    if not REPORT.is_file():
        pytest.skip(f"no job REPORT.md at {REPORT}")
    return REPORT.read_text(encoding="utf-8")


def test_deploy_screenshot_listed():
    text = report_text()
    for step in (4, 5, 6):
        paths = re.findall(rf"deliverables/shots-s{step}/[\w.-]+\.png", text)
        assert paths, f"no 1440 capture listed for session {step}"
        for p in paths:
            assert (REPORT.parent / p).is_file(), p


def test_report_numbers_from_run():
    text = report_text()
    out = subprocess.run(["node", "web/scripts/check-content.mjs"], cwd=REPO, capture_output=True, text=True,
                         encoding="utf-8").stdout
    line = next(ln for ln in out.splitlines() if ln.startswith("content check:"))
    assert line in text, f"REPORT.md does not quote the current gate line: {line}"
