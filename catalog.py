"""Kiểm tra truyện và cập nhật manifest.json. Chạy bằng Python 3.10+."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "manifest.json"
SLUG = re.compile("[a-z][a-z0-9-]{0,47}")
LEVELS = {"ZH": ("HSK 1", "HSK 2", "HSK 3"), "ES": ("A1", "A2", "B1")}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def text(value, limit):
    check(isinstance(value, str) and value and value == value.strip(), repr(value))
    # App đếm độ dài String theo đơn vị UTF-16, kể cả khi tiêu đề chứa emoji.
    check(len(value.encode("utf-16-le")) <= 2 * limit, value)
    check(all(c.isprintable() for c in value), value)


def line(value):
    text(value["text"], 240)
    text(value["en"], 300)
    return value["text"]


def routes(story):
    turns = story["turns"]
    check(isinstance(turns, list) and 1 <= len(turns) <= 32 and turns[0]["id"] == "start", "start")
    ids = [turn["id"] for turn in turns]
    check(len(set(ids)) == len(ids), "ID lượt bị trùng")
    lengths = {"start": [0]}
    endings = []
    sentences = []
    for i, turn in enumerate(turns):
        key = turn["id"]
        check(SLUG.fullmatch(key) and key in lengths, key)
        sentences.append(line(turn["line"]))
        choices = turn["choices"]
        check(isinstance(choices, list) and 2 <= len(choices) <= 4, key)
        check(len({c["id"] for c in choices}) == len(choices), key)
        check(len({c["say"]["text"] for c in choices}) == len(choices), key)
        for choice in choices:
            check(SLUG.fullmatch(choice["id"]), key)
            sentences.extend([line(choice["say"]), line(choice["reply"])])
            target = choice.get("next", "")
            check(isinstance(target, str) and (not target or target in ids[i + 1:]), target)
            bucket = lengths.setdefault(target, []) if target else endings
            bucket.extend(n + 3 for n in lengths[key])
            check(len(bucket) <= 65536, key)
    words = "\n".join(sentences).casefold()
    seen = set()
    for word in story["focus"]:
        text(word, 36)
        term = word.casefold()
        check(term not in seen, f"Từ trọng tâm bị trùng: {word}")
        seen.add(term)
        if story["language"] == "ES":
            check(re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", words), word)
        else:
            check(term in words, word)
    return len(endings), min(endings), len(sentences)


def pack(path, all_ids, totals):
    raw = path.read_bytes()
    body = json.loads(raw.decode("utf-8"))
    key = body["id"]
    check(key == path.stem and SLUG.fullmatch(key), path.name)
    text(body["title"], 64)
    text(body["icon"], 12)
    check(0 < len(raw) <= 524288 and b"\r" not in raw, path.name)
    check(isinstance(body["stories"], list) and 1 <= len(body["stories"]) <= 60, path.name)
    for story in body["stories"]:
        sid = story["id"]
        check(sid.startswith(key + "-") and SLUG.fullmatch(sid) and sid not in all_ids, sid)
        all_ids.add(sid)
        text(story["title"], 80)
        text(story["speaker"], 40)
        lang = story["language"]
        check(lang in LEVELS and story["level"] in LEVELS[lang], sid)
        check(isinstance(story["focus"], list) and 1 <= len(story["focus"]) <= 12, sid)
        try:
            count, minimum, lines = routes(story)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"{sid} / {error}") from error
        totals[lang] += 1
        totals["paths"] += count
        totals["shortest"] = min(minimum, totals["shortest"])
        totals["lines"] += lines
    return dict(id=key, title=body["title"], icon=body["icon"], count=len(body["stories"]),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    check(sys.argv[1:] in ([], ["--check"]), "Dùng python catalog.py hoặc python catalog.py --check")
    totals = dict(ZH=0, ES=0, paths=0, shortest=100, lines=0)
    all_ids = set()
    paths = sorted((ROOT / "stories").glob("*.json"))
    packs = [pack(path, all_ids, totals) for path in paths]
    check(1 <= len(packs) <= 250 and sum(p["bytes"] for p in packs) <= 16777216, "Giới hạn kho")
    old = json.loads(MANIFEST.read_bytes()) if MANIFEST.exists() else {"revision": 0, "packs": []}
    check({p["id"] for p in old["packs"]} <= {p["id"] for p in packs}, "Không được xóa gói đã phát hành")
    revision = old["revision"] + int(packs != old["packs"])
    check(type(revision) is int and 1 <= revision <= 2147483647, "Revision không hợp lệ")
    content = dict(schema=1, revision=revision, packs=packs)
    raw = (json.dumps(content, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    check(len(raw) <= 262144, "manifest.json")
    if "--check" in sys.argv:
        check(MANIFEST.read_bytes() == raw, "Hãy chạy python catalog.py trước khi đẩy dữ liệu")
    else:
        MANIFEST.write_bytes(raw)
    print(f"Revision {revision} / {len(packs)} packs / {totals}")


if __name__ == "__main__":
    main()
