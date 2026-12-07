"""Pinned inputs and paragraph-level provenance for Vcorplus."""
import bz2
import hashlib
import json
import os
import re
import shutil
import sqlite3
import tarfile
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

from common import HERE, digest_file

LOCK = json.loads((HERE / "sources.lock.json").read_text(encoding="utf8"))
KUBE_REV = LOCK["sources"]["kubernetes"]["revision"]
BIBLE_REV = LOCK["sources"]["vie1934"]["revision"]
RESIDUE = re.compile(r"\{\{|\}\}|\[\[|\]\]|__\w+__|</?[a-zA-Z][^>]{0,180}>|https?://|www\.|[|\ufffd\x00-\x08\x0e-\x1f]|[\u200b-\u200f\u202a-\u202e\ufeff]")
ENDING = re.compile(r"""[.!?…]['"”’»\)\]]*$""")
HEADERS = {"tham khảo", "xem thêm", "liên kết ngoài", "chú thích", "nguồn tham khảo", "đọc thêm"}


ANALYSIS_FILES = ("VnCoreNLP-1.2.jar", "models/wordsegmenter/vi-vocab", "models/wordsegmenter/wordsegmenter.rdr",
                  "vi_vtb-ud-dev.conllu", "vi_vtb-ud-test.conllu")


def fetch(cache, names=None):
    for name in LOCK["files"] if names is None else names:
        spec = LOCK["files"][name]
        dest = cache / name
        if dest.is_file() and digest_file(dest) == spec["sha256"]:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                part = Path(tmp.name)
            try:
                if "vendored" in spec:
                    shutil.copyfile(HERE / spec["vendored"], part)
                else:
                    req = urllib.request.Request(spec["url"], headers={"User-Agent": "Vcorplus/1.0"})
                    with urllib.request.urlopen(req, timeout=120) as r, part.open("wb") as out:
                        shutil.copyfileobj(r, out, 1024 * 1024)
                if digest_file(part) != spec["sha256"]:
                    raise ValueError(f"input digest mismatch: {name}")
                os.replace(part, dest)
                break
            except (OSError, ValueError):
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
            finally:
                part.unlink(missing_ok=True)


def row(source, doc, part, text, title, url, author):
    return dict(source=source, doc_id=source + ":" + doc, part=part, text=text,
                title=title, url=url, attribution=author)


def tatoeba(cache):
    with bz2.open(cache / "tatoeba.tsv.bz2", "rt", encoding="utf8") as stream:
        for line in stream:
            number, lang, text, author, _, _ = line.rstrip("\r\n").split("\t")
            if lang == "vie" and author and author != r"\N":
                yield row("tatoeba", number, 0, text, "", "https://tatoeba.org/en/sentences/show/" + number, author)


def historical(cache):
    url = f"https://github.com/BibleNLP/ebible/blob/{BIBLE_REV}/corpus/vie-vie1934.txt#L"
    author = "William Cadman • Christian and Missionary Alliance • eBible.org / BibleNLP"
    with (cache / "vie1934.txt").open(encoding="utf8") as text, (cache / "vref.txt").open(encoding="utf8") as refs:
        for i, (verse, ref) in enumerate(zip(text, refs, strict=True), 1):
            ref = ref.strip()
            yield row("vie1934", ref.split()[0], i, verse.strip(), ref, url + str(i), author)


def technical(cache):
    from markdown_it import MarkdownIt
    md = MarkdownIt("commonmark")
    prefix = f"website-{KUBE_REV}/content/vi/"
    with tarfile.open(cache / "k8s.tar.gz", mode="r|gz") as archive:
        for member in archive:
            if not (member.isfile() and member.name.startswith(prefix) and member.name.endswith(".md")):
                continue
            rel = member.name.split("/", 1)[1]
            if not rel.startswith(("content/vi/docs/", "content/vi/blog/")):
                continue
            source = archive.extractfile(member).read().decode("utf8")
            source = re.sub(r"\A---\s*\n.*?\n---[ \t]*\r?\n", "", source, count=1, flags=re.S)
            source = re.sub(r"<!--.*?-->", "", source, flags=re.S)
            tokens = md.parse(source)
            for i, token in enumerate(tokens):
                if token.type != "inline" or not token.children or not i or tokens[i-1].type != "paragraph_open":
                    continue
                text = "".join(c.content if c.type in {"text", "code_inline"} else " "
                               if c.type in {"hardbreak", "softbreak"} else "" for c in token.children)
                yield row("kubernetes", rel, i, text, "", f"https://github.com/kubernetes/website/blob/{KUBE_REV}/{quote(rel)}",
                          "The Kubernetes Authors")


def encyclopedia(cache, work):
    import pyarrow.parquet as pq
    # The input is ordered by article creation time. A disk sort gives every eligible
    # article a deterministic, order-independent priority and bounds the working RAM.
    with sqlite3.connect(work / "articles.sqlite") as db:
        db.execute("CREATE TABLE pages (rank BLOB, id TEXT, title TEXT, body TEXT)")
        table = pq.ParquetFile(cache / "uvw-train.parquet")
        for batch in table.iter_batches(batch_size=512, columns=["id", "title", "content", "quality_score", "main_category"]):
            rows = []
            for a in batch.to_pylist():
                if (a["quality_score"] or 0) < 6 or not a["id"] or not a["title"] or not a["content"]:
                    continue
                if (a["main_category"] or "").casefold() in {"trang định hướng wikimedia", "mục nội bộ wikimedia"}:
                    continue
                priority = hashlib.sha256(("vcorplus-1/" + a["id"]).encode()).digest()[:12]
                rows.append((priority, a["id"], a["title"], a["content"]))
            db.executemany("INSERT INTO pages VALUES (?,?,?,?)", rows)
        db.commit()
        cursor = db.execute("SELECT id,title,body FROM pages ORDER BY rank,id")
        for ident, title, text in cursor:
            url = "https://vi.wikipedia.org/wiki/" + quote(ident.replace(" ", "_"), safe="")
            # Ignore section headings, lists, unresolved templates and references.
            paragraphs = []
            for i, line in enumerate(text.splitlines()):
                line = line.strip()
                if line.casefold().strip(" =:") in HEADERS:
                    break
                if (45 <= len(line) <= 4000 and not line.startswith(("*", "#", "=", "!", ";", ":"))
                        and ENDING.search(line) and not RESIDUE.search(line)):
                    paragraphs.append((i, line))
                if len(paragraphs) == 12:
                    break
            for i, line in paragraphs:
                yield row("uvw", ident, i, line, title, url, "Cộng đồng Wikipedia tiếng Việt • Underthesea NLP")


def candidates(cache, work):
    yield from tatoeba(cache)
    yield from technical(cache)
    yield from historical(cache)
    yield from encyclopedia(cache, work)


def benchmark(cache):
    from common import sentence_hash
    excluded = set()
    for spec in ("dev", "test"):
        with (cache / f"vi_vtb-ud-{spec}.conllu").open(encoding="utf8") as f:
            for line in f:
                match = re.match(r"^#\s*text\s*=\s*(.*)", line)
                if match:
                    excluded.add(sentence_hash(match[1]))
    if not excluded:
        raise ValueError("empty UD VTB held-out index")
    return excluded
