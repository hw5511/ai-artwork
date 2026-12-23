"""Vas console entry point and resumable artifact pipeline."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import ipaddress
import socket
import re
import shutil
import sys
import tempfile
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urldefrag, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener, getproxies, proxy_bypass

from vas_media import cuts, opening_frames, probe, sheets
from vas_audio import EARSHOT_LISTEN_HINT, earshot_command, earshot_timeline_state, sound, transcript

STEPS = ("fetch", "cuts", "sheets", "transcript", "sound")
SCHEMA = 1


def write_text(path: Path, text: str) -> None:
    try:
        if path.read_text(encoding="utf-8") == text:
            return
    except (OSError, UnicodeError):
        pass
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=path.parent,
        prefix=".vas-", delete=False,
    ) as fp:
        temp = Path(fp.name)
        try:
            fp.write(text)
        except BaseException:
            fp.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def write_json(path: Path, data) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def is_url(value: str) -> bool:
    return value.lower().startswith(("https://", "http://"))


def safe_slug(value: str) -> str:
    return re.sub(r"[^\w-]+", "-", value, flags=re.UNICODE).strip("-_")[:48] or "video"


def out_for(value: str, root: Path) -> Path:
    if is_url(value):
        url = urlsplit(value)
        key = value
        label = f"{url.hostname or 'video'}-{Path(unquote(url.path)).stem}"
    else:
        source = Path(value).expanduser().resolve()
        label = source.stem
        key = str(source)
        previous = read_json(source.parent / "status.json", {})
        entry = previous.get("steps", {}).get("fetch", {}) if isinstance(previous, dict) else {}
        if entry.get("video") == source.name:
            return source.parent
    return root / f"{safe_slug(label)}-{hashlib.sha256(key.encode()).hexdigest()[:10]}"


def stamp(path: Path) -> list[int]:
    stat = path.stat()
    return [stat.st_size, stat.st_mtime_ns]


def present(out: Path, entries: list[str]) -> bool:
    return bool(entries) and all((out / name).is_file() for name in entries)


def info_for(video: Path, title: str, url=None, uploader=None) -> dict:
    return {"title": title, "uploader": uploader, "url": url,
            "duration": probe(video)["duration"]}


class DownloadLog:
    def __init__(self):
        self.reason = None

    def debug(self, _msg):
        pass

    def warning(self, _msg):
        pass

    def error(self, msg):
        self.reason = msg


def download(url: str, target: Path) -> tuple[Path, dict]:
    import yt_dlp

    logger = DownloadLog()
    options = {
        "format": (
            "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]"
            "/best[height<=1080][ext=mp4]"
            "/bestvideo[height<=1080]+bestaudio/best[height<=1080]"
            "/best[height<=?1080][ext=mp4]/best[height<=?1080][ext=webm]"
        ),
        "merge_output_format": "mp4",
        "postprocessors": [{"key": "FFmpegVideoRemuxer", "preferedformat": "mp4"}],
        "outtmpl": str(target / "source.%(ext)s"),
        "noplaylist": True, "quiet": True, "no_warnings": True,
        "logger": logger, "socket_timeout": 20, "retries": 2,
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        result = ydl.extract_info(url, download=True)
    video = target / "source.mp4"
    if not isinstance(result, dict) or not video.is_file():
        raise RuntimeError(logger.reason or "1080p 이하 MP4 파일을 받지 못했습니다. 원본 파일을 확인해 주세요.")
    if probe(video)["height"] > 1080:
        raise RuntimeError("다운로드 영상 높이가 1080px을 넘습니다.")
    return video, info_for(video, result.get("title") or "제목 없음",
                           result.get("webpage_url") or url, result.get("uploader"))


def get_source(value: str, out: Path) -> tuple[Path, dict]:
    if is_url(value):
        return download(value, out)
    source = Path(value).expanduser().resolve(strict=True)
    if not source.is_file():
        raise ValueError("영상 파일을 지정해 주세요.")
    video = out / ("source" + (source.suffix or ".mp4"))
    shutil.copy2(source, video)
    return video, info_for(video, source.stem)


def clean_inline(value) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def write_manifest(out: Path, video: Path, state: dict) -> dict:
    artifacts = {}
    for name in STEPS:
        entry = state["steps"].get(name, {})
        if entry.get("status") in ("ok", "skipped"):
            artifacts[name] = [f for f in entry.get("files", []) if (out / f).is_file()]
    artifacts["reports"] = ["manifest.json", "summary.md", "status.json"]
    if (out / "analysis.md").is_file():
        artifacts["reports"].append("analysis.md")
    manifest = {
        "schema": SCHEMA, "video": video.name if video.parent == out else str(video),
        "source": state["input"], "artifacts": artifacts,
        "steps": {name: entry["status"] for name, entry in state["steps"].items()},
    }
    write_json(out / "manifest.json", manifest)
    return manifest


def write_summary(out: Path, video: Path, state: dict) -> None:
    def available(step, filename, default):
        if state["steps"].get(step, {}).get("status") not in ("ok", "skipped"):
            return default
        return read_json(out / filename, default)

    info = available("fetch", "info.json", {})
    duration = info.get("duration") or probe(video)["duration"]
    shot_list = available("cuts", "cuts.json", [])
    tr = available("transcript", "transcript.json", {})
    audio = available("sound", "sound.json", {})
    shots = available("sheets", "sheets.json", {})
    evidence = ", ".join(
        f'[{frame["timecode"]}]({frame["path"]})' for frame in shots.get("opening", [])
    )
    opening_words = []
    for segment in tr.get("segments", []):
        for word in segment.get("words", []) or []:
            if word.get("start") is not None and word["start"] < 3:
                opening_words.append(clean_inline(word.get("word", word.get("text"))))
    opening = " ".join(filter(None, opening_words))
    early = [f'{c["start"]:.3f}초' for c in shot_list if 0 < c["start"] < 3]
    mean = sum(c["end"] - c["start"] for c in shot_list) / len(shot_list) if shot_list else None
    lufs = audio.get("integrated_lufs")
    word_count = tr.get("word_count") if tr.get("status") == "ok" else None
    word_label = f"{word_count}개 (자동 전사 기준)" if word_count is not None else "측정 없음"
    notes = [
        f"- {name}: {entry['reason']}"
        for name, entry in state["steps"].items()
        if entry.get("reason") and name in ("transcript", "sound")
    ]
    lines = [
        "# " + (clean_inline(info.get("title")) or "영상 분석 자료"),
        "",
        f"- 길이: {duration:.3f}초",
        f"- 샷 수: {len(shot_list)}" if shot_list else "- 샷 수: 측정 없음",
        f"- 평균 샷 길이: {mean:.3f}초" if mean is not None else "- 평균 샷 길이: 측정 없음",
        f"- 통합 음량: {lufs:.1f} LUFS" if lufs is not None else "- 통합 음량: 측정 없음",
        f"- 발화 단어 수: {word_label}",
        *notes,
        "", "## 첫 3초", "",
        "- 검출된 컷 전환: " + (", ".join(early) or ("없음" if shot_list else "미검출/미실행")),
        "- 자동 전사: " + (opening or ("확인된 단어 없음" if tr else "미실행 또는 실행 실패")),
        "- 화면 확인용 원본 크기 프레임: " + (evidence or "미생성"),
        "- 화면 내용: 프레임과 영상을 직접 열어 확인하세요. 이 요약은 시각적 내용을 추정하지 않습니다.",
        "",
    ]
    write_text(out / "summary.md", "\n".join(lines))


def setup_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def installed(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def ffmpeg_ready() -> bool:
    return all(shutil.which(s) for s in ("ffmpeg", "ffprobe"))


def ffmpeg_hint() -> str:
    return ("ffmpeg와 ffprobe를 PATH에 추가해 주세요. "
            "Windows: winget install Gyan.FFmpeg (터미널 다시 열기). "
            "macOS: brew install ffmpeg. Linux: 배포판 패키지 관리자에서 ffmpeg 설치.")


def doctor() -> int:
    ok = sys.version_info >= (3, 10)
    print(f"Python: {sys.version.split()[0]} ({'정상' if ok else '3.10 이상 필요'})")
    for package, module in (("yt-dlp", "yt_dlp"), ("faster-whisper", "faster_whisper"), ("Pillow", "PIL")):
        exists = installed(module)
        ok = ok and exists
        print(f"{package}: {'설치됨' if exists else '없음 (python -m pip install .)'}")
    for program in ("ffmpeg", "ffprobe"):
        path = shutil.which(program)
        print(f"{program}: {path or 'PATH에 없음'}")
    if not ffmpeg_ready():
        print(ffmpeg_hint())
        ok = False
    earshot = earshot_command()
    print(f"earshot (선택) base: {'사용 가능' if earshot else '없음'}")
    timeline = earshot_timeline_state(earshot)
    print("earshot " + {
        "ready": "timeline: 의존성 있음 (모델 다운로드·실행은 별도)",
        "listen_missing": EARSHOT_LISTEN_HINT,
        "base_missing": "timeline unavailable: earshot base not installed",
        "external_unverified": "timeline: 외부 CLI 환경은 실행 전 확인할 수 없음",
    }[timeline])
    return 0 if ok else 1


class Job:
    def __init__(self, value: str, args: argparse.Namespace):
        self.value = value
        self.args = args
        self.out = out_for(value, args.output).resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        prev = read_json(self.out / "status.json", {})
        self.state = prev if isinstance(prev, dict) and prev.get("schema") == SCHEMA else {
            "schema": SCHEMA, "input": value, "steps": {},
        }

    def stage(self, name, key, func):
        entry = self.state["steps"].get(name, {})
        if (not self.args.force and entry.get("key") == key and
                entry.get("status") in ("ok", "skipped") and
                present(self.out, entry.get("files", []))):
            note = f" ({entry['reason']})" if entry.get("reason") else ""
            print(f"[{self.out.name}] {name}: 기존 결과{note}")
            return entry
        try:
            entry = func()
            entry.setdefault("status", "ok")
            entry["key"] = key
            if entry["status"] != "error" and not present(self.out, entry.get("files", [])):
                raise RuntimeError("기대했던 출력 파일이 없습니다.")
        except Exception as e:
            reason = clean_inline(str(e)).replace("\x00", "")[:2000] or type(e).__name__
            entry = {"status": "error", "reason": reason}
        self.state["steps"][name] = entry
        write_json(self.out / "status.json", self.state)
        message = entry.get("reason") or {"ok": "완료", "skipped": "건너뜀"}.get(entry["status"], "")
        print(f"[{self.out.name}] {name}: {message}")
        return entry

    def fetch(self):
        local = None if is_url(self.value) else Path(self.value).expanduser().resolve()
        key = ["url", self.value] if local is None else [
            "file", str(local), stamp(local) if local.is_file() else None]
        previous = self.state["steps"].get("fetch", {})
        if local is not None and local.parent == self.out and previous.get("video") == local.name:
            key = previous.get("key", key)

        def process():
            with tempfile.TemporaryDirectory(prefix=".vas-fetch-", dir=self.out) as temp:
                source, info = get_source(self.value, Path(temp))
                video = self.out / source.name
                source.replace(video)
            write_json(self.out / "info.json", info)
            return {"files": [video.name, "info.json"], "video": video.name}
        record = self.stage("fetch", key, process)
        return None if record["status"] == "error" else self.out / record["video"]

    def run(self):
        cmd = self.args.command
        if cmd in ("fetch", "all"):
            video = self.fetch()
            if video is None:
                return False
            if cmd == "fetch":
                return True
        else:
            video = Path(self.value).expanduser().resolve()
            if not video.is_file():
                def fail():
                    raise ValueError("영상 파일을 찾지 못했습니다.")
                self.stage(cmd, ["missing", self.value], fail)
                return False

        video_sig = [str(video), *stamp(video)]
        failures = False
        cuts_file = self.out / "cuts.json"
        if cmd in ("all", "cuts", "sheets"):
            def do_cuts():
                cuts(video, self.out, threshold=self.args.threshold, min_shot=self.args.min_shot)
                return {"files": ["cuts.json", "cuts.csv"]}
            entry = self.stage("cuts", [video_sig, self.args.threshold, self.args.min_shot], do_cuts)
            cut_failed = entry["status"] == "error"
            failures |= cut_failed
            if cmd in ("all", "sheets") and not cut_failed:
                def do_sheets():
                    data = sheets(video, self.out, read_json(cuts_file), frames_per_cut=self.args.frames_per_cut)
                    data["opening"] = opening_frames(video, self.out)
                    write_json(self.out / "sheets.json", data)
                    return {"files": ["sheets.json", *data["sheets"], *(
                        f["path"] for f in data["frames"] + data["opening"])]}
                entry = self.stage("sheets", [video_sig, stamp(cuts_file), self.args.frames_per_cut, "4x2-480"], do_sheets)
                failures |= entry["status"] == "error"
            elif cmd in ("all", "sheets"):
                self.state["steps"].pop("sheets", None)
                write_json(self.out / "status.json", self.state)
        if cmd in ("all", "transcript"):
            def do_transcript():
                data = transcript(video, self.out, model=self.args.model, language=self.args.language)
                status = data.get("status", "ok")
                return {"status": status, "files": ["transcript.json", "transcript.srt"], "reason": data.get("reason")}
            entry = self.stage("transcript", [video_sig, self.args.model, self.args.language], do_transcript)
            failures |= entry["status"] == "error"
        if cmd in ("all", "sound"):
            def do_sound():
                data = sound(video, self.out)
                status = data.get("status", "ok")
                files = ["sound.json", "earshot.json"]
                if status == "ok":
                    files.extend(["audio-16k-mono.wav", "audio-44k-stereo.wav"])
                earshot = data.get("earshot", {})
                note = data.get("reason") or (earshot.get("reason") if isinstance(earshot, dict) else None)
                return {"status": status, "files": files, "reason": note}
            entry = self.stage("sound", [video_sig, earshot_timeline_state(earshot_command()), "listen-v1"], do_sound)
            failures |= entry["status"] == "error"
        if cmd == "all":
            write_summary(self.out, video, self.state)
            write_manifest(self.out, video, self.state)
        return not failures


def less_than(lo, hi):
    def value(raw):
        try:
            number = float(raw)
        except ValueError:
            raise argparse.ArgumentTypeError("숫자를 입력해 주세요.") from None
        if not lo <= number <= hi:
            raise argparse.ArgumentTypeError(f"{lo}~{hi} 사이 숫자를 입력해 주세요.")
        return number
    return value


def make_parser():
    parser = argparse.ArgumentParser(prog="vas", description="영상 분석용 증거 자료를 준비합니다.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="설치 상태 확인")
    for name, label in zip((*STEPS, "all"), (
        "URL 다운로드 또는 로컬 영상 복사", "장면 전환 검출", "대표 프레임과 콘택트 시트",
        "자막과 단어 타임스탬프", "음량과 무음 구간", "전체 자료 생성")):
        p = sub.add_parser(name, help=label)
        p.add_argument("inputs", nargs="+" if name in ("fetch", "all") else 1, metavar="영상")
        p.add_argument("--output", "--out", type=Path, default=Path("video-analysis"), help="영상별 결과 폴더의 상위 폴더")
        p.add_argument("--force", action="store_true", help="기존 결과를 다시 계산")
        if name in ("cuts", "sheets", "all"):
            p.add_argument("--threshold", type=less_than(0, 1), default=.32)
            p.add_argument("--min-shot", "--min-shot-length", type=less_than(0.001, 86400), default=.45)
        if name in ("sheets", "all"):
            p.add_argument("--frames-per-cut", type=int, choices=[1, 3], default=3)
        if name in ("transcript", "all"):
            p.add_argument("--model", default="small")
            p.add_argument("--language", choices=["auto", "ko", "en"], default="auto")
    return parser


NO_PAGE_VIDEO = "page URL has no downloadable video; give the mp4 URL or a file"
PAGE_LIMIT = 4 * 1024 * 1024


def public_http_url(url: str) -> bool:
    try:
        p = urlsplit(url)
        if (p.scheme not in ("http", "https") or not p.hostname or
                p.username is not None or p.password is not None or p.port not in (None, 80, 443)):
            return False
        try:
            addresses = socket.getaddrinfo(p.hostname, p.port, type=socket.SOCK_STREAM)
        except socket.gaierror:
            # With remote DNS, permit only the known public awards origin,
            # never an arbitrary URL from an untrusted page.
            return (p.scheme == "https" and p.hostname == "adawards.ad.co.kr" and
                    p.port in (None, 443) and bool(getproxies().get("https")) and
                    not proxy_bypass(p.hostname))
        return bool(addresses) and all(ipaddress.ip_address(a[4][0]).is_global for a in addresses)
    except (ValueError, OSError):
        return False


class PageRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not public_http_url(newurl):
            raise ValueError("Page redirected to a non-public address.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def award_entry(url: str):
    parts = urlsplit(url)
    if parts.hostname == "adawards.ad.co.kr":
        return re.fullmatch(r"/annual/winners/([0-9]+)/?", parts.path)
    return None


def award_mp4(filename: str) -> str | None:
    if re.fullmatch(r"[0-9]{4}/w[0-9]+/w[0-9]+(?:-[0-9]+)?\.mp4", filename):
        return "https://adawards.ad.co.kr/data/entry/file/" + filename
    return None


def award_json_links(raw: bytes, page_url: str) -> list[str]:
    # The Awards server can return the public player metadata as JSON.
    entry = award_entry(page_url)
    if not entry:
        return []
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        return []
    winner = data.get("awardWinner") if isinstance(data, dict) else None
    if not isinstance(winner, dict) or str(winner.get("oid")) != entry.group(1):
        return []
    files = winner.get("openFiles")
    if not isinstance(files, list):
        return []
    links = {}
    for item in files:
        if isinstance(item, dict) and item.get("fileExtension") == "mp4":
            if item.get("fileFormat") != "video/mp4":
                continue
            link = award_mp4(f"{item.get('path')}/{item.get('name')}.mp4".lower())
            if link:
                links[link] = None
    return list(links)


class PageVideoLinks(HTMLParser):
    def __init__(self, award_buttons: bool):
        super().__init__()
        self.award_buttons = award_buttons
        self.links = []
        self.base = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        # The public Korean Advertising Awards player uses these buttons
        # and this same-origin media directory when a viewer clicks play.
        if (self.award_buttons and tag == "button" and
                "btn-view" in (fields.get("class") or "").split() and
                (fields.get("data-type") or "").lower() == "mp4"):
            filename = (fields.get("data-name") or "").lower()
            if link := award_mp4(filename):
                self.links.append(link)
        if tag == "base" and not self.base:
            self.base = fields.get("href")
        src = fields.get("src")
        media_type = (fields.get("type") or "").lower()
        if src and (tag == "video" or (tag == "source" and not media_type.startswith(("image/", "audio/")))):
            self.links.append(src)
        href = fields.get("href")
        try:
            if href and unquote(urlsplit(href).path).lower().endswith((".mp4", ".webm", ".m3u8")):
                self.links.append(href)
        except ValueError:
            pass
        name = (fields.get("property") or fields.get("name") or "").lower()
        if tag == "meta" and name in ("og:video", "og:video:url", "og:video:secure_url") and fields.get("content"):
            self.links.append(fields["content"])


def parse_page_videos(html: str, page_url: str) -> list[str]:
    parser = PageVideoLinks(bool(award_entry(page_url)))
    parser.feed(html)
    base = page_url
    if parser.base:
        try:
            proposed = urljoin(base, parser.base)
            if is_url(proposed):
                base = proposed
        except ValueError:
            pass
    links = {}
    for raw in parser.links:
        if not raw.strip():
            continue
        try:
            url = urldefrag(urljoin(base, raw.strip())).url
            parts = urlsplit(url)
            if is_url(url) and parts.hostname and parts.username is None and parts.password is None:
                links[url] = None
        except ValueError:
            pass
    return list(links)


def discover_page_videos(url: str) -> list[str]:
    if not public_http_url(url):
        return []
    req = Request(url, headers={"Accept": "text/html, application/xhtml+xml"})
    with build_opener(PageRedirects()).open(req, timeout=15) as response:
        kind = response.headers.get_content_type()
        page_url = response.geturl()
        if kind not in ("text/html", "application/xhtml+xml") and not (
                kind == "application/json" and award_entry(page_url)):
            return []
        raw = response.read(PAGE_LIMIT + 1)
        if len(raw) > PAGE_LIMIT:
            raise ValueError("Page HTML exceeds 4 MiB.")
        if kind == "application/json":
            return [link for link in award_json_links(raw, page_url) if public_http_url(link)]
        try:
            html = raw.decode(response.headers.get_content_charset() or "utf-8", errors="replace")
        except LookupError:
            html = raw.decode("utf-8", errors="replace")
        return [link for link in parse_page_videos(html, response.geturl()) if public_http_url(link)]


def run_input(value: str, args) -> bool:
    job = Job(value, args)
    can_expand = args.command in ("all", "fetch") and is_url(value)
    previous = job.state["steps"].get("fetch", {})
    if can_expand and not args.force and previous.get("status") == "expanded":
        links = previous.get("videos", [])
        # Do not follow a non-public destination from the saved page index.
        if links and all(public_http_url(link) for link in links):
            return all([Job(link, args).run() for link in links])
    if job.run():
        return True
    error = job.state["steps"].get("fetch", {}).get("reason", "")
    if not can_expand or "unsupported url" not in str(error).lower():
        return False
    try:
        links = [link for link in discover_page_videos(value) if link != value]
    except (OSError, ValueError) as exc:
        print(f"Page video lookup failed: {exc}", file=sys.stderr)
        links = []
    if not links:
        job.state["steps"]["fetch"]["page_hint"] = NO_PAGE_VIDEO
        write_json(job.out / "status.json", job.state)
        print(NO_PAGE_VIDEO, file=sys.stderr)
        return False
    outcomes = [Job(link, args).run() for link in links]
    job.state["steps"]["fetch"].update({
        "status": "expanded" if all(outcomes) else "error",
        "videos": links, "video_folders": [out_for(link, args.output).name for link in links],
        "reason": "Direct video links processed independently.",
    })
    write_json(job.out / "status.json", job.state)
    return all(outcomes)


def main(argv=None) -> int:
    if argv is None:
        setup_utf8()
    args = make_parser().parse_args(argv)
    if args.command == "doctor":
        return doctor()
    if not ffmpeg_ready():
        print(ffmpeg_hint(), file=sys.stderr)
        return 2
    failed = False
    for value in args.inputs:
        try:
            if not run_input(value, args):
                failed = True
        except (ValueError, OSError) as e:
            failed = True
            print(f"{args.command} 오류: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
