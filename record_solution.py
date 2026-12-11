"""Record one accepted solution locally, without contacting LeetCode."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from datetime import date, datetime, time, timezone
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
LANGUAGES = {"java", "py", "cpp", "c", "cs", "go", "js", "ts", "rs", "kt", "rb", "swift", "sql", "sh"}


def problem_slug(value):
    if "://" in value:
        url = urlsplit(value)
        parts = url.path.strip("/").split("/")
        if url.scheme != "https" or url.netloc not in {"leetcode.com", "www.leetcode.com"} or len(parts) < 2 or parts[0] != "problems":
            raise ValueError("Use a problem slug or an https://leetcode.com/problems/... URL.")
        value = parts[1]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
        raise ValueError("Invalid problem slug.")
    return value


def write_atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def record(root, problem, source, language, title=None, solved_on=None, submission_id=None, replace=False):
    slug = problem_slug(problem)
    if language not in LANGUAGES:
        raise ValueError("Unsupported file extension; use --language to specify one.")
    source.decode("utf-8")
    if not source.strip() or b"\0" in source:
        raise ValueError("Supply non-empty UTF-8 source code.")
    now = datetime.now(timezone.utc)
    when = datetime.combine(solved_on, time(), timezone.utc) if solved_on else now
    if when.date() > now.date():
        raise ValueError("Solve date cannot be in the future.")
    if submission_id is not None and not re.fullmatch(r"[0-9]+", submission_id):
        raise ValueError("--submission-id must be numeric.")
    digest = hashlib.sha256(source).hexdigest()
    entry_id = submission_id or f"local:{slug}:{language}:{when.date().isoformat()}:{digest}"
    log_path = root / "submissions_log.json"
    if log_path.is_symlink():
        raise ValueError("Refusing to write a symlinked review log.")
    entries = json.loads(log_path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or any(not isinstance(item, dict) or not {"id", "slug", "ts"} <= item.keys() or type(item["ts"]) is not int for item in entries):
        raise ValueError("Unrecognized review log; nothing changed.")
    existing = next((item for item in entries if str(item["id"]) == entry_id), None)
    if existing is not None and existing["slug"] != slug:
        raise ValueError("That submission ID is already logged for a different problem.")
    archive = root / "auto_sync_bot" / "submissions"
    legacy = sorted(path for path in archive.glob(f"*-{slug}") if path.is_dir() and path.name.split("-", 1)[0].isdigit())
    folder = archive / slug
    if not folder.exists() and len(legacy) == 1:
        folder = legacy[0]
    if not folder.resolve().is_relative_to(root.resolve()):
        raise ValueError("Archive folder is outside the checkout.")
    saved = folder / f"{slug}.{language}"
    if saved.is_symlink():
        raise ValueError("Refusing to write to a symlink.")
    old = saved.read_bytes() if saved.exists() else None
    if old is not None and old != source and not replace:
        raise ValueError("A different version is already saved. Use --replace to update it; Git retains the previous version after commit.")
    if old != source:
        folder.mkdir(parents=True, exist_ok=True)
        write_atomic(saved, source)
    if existing is None:
        old_title = next((item.get("title") for item in reversed(entries) if item["slug"] == slug and item.get("title")), None)
        entries.append({"id": entry_id, "slug": slug, "title": title or old_title or slug.replace("-", " ").title(), "ts": int(when.timestamp())})
        entries.sort(key=lambda item: item["ts"])
        write_atomic(log_path, json.dumps(entries, indent=2).encode("utf-8") + b"\n")
    return saved.relative_to(root), existing is None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", help="LeetCode problem slug or URL")
    parser.add_argument("file", help="Solution file, or - to read from stdin")
    parser.add_argument("--language", choices=sorted(LANGUAGES), help="File extension, required with stdin")
    parser.add_argument("--title", help="Override the displayed problem title")
    parser.add_argument("--date", type=date.fromisoformat, help="UTC solve date (YYYY-MM-DD); defaults to now")
    parser.add_argument("--submission-id", help="Optional LeetCode submission ID; useful for backfilling existing log entries")
    parser.add_argument("--replace", action="store_true", help="Replace a previously archived solution for this language")
    args = parser.parse_args()
    try:
        source = sys.stdin.buffer.read() if args.file == "-" else Path(args.file).read_bytes()
        language = args.language or Path(args.file).suffix[1:].lower()
        path, added = record(ROOT, args.problem, source, language, args.title, args.date, args.submission_id, args.replace)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Could not record solution: {exc}\n")
    print(f"{path} | {'review logged' if added else 'already logged'}. Review and commit these changes, then push to GitHub.")


if __name__ == "__main__":
    main()
