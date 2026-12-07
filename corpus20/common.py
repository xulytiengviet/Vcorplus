"""Stable release identifiers and counting rules. The public reader uses only the standard library."""
import hashlib
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = 20_000_000
SPLITS = ("train", "validation", "test")
NON_WORD = re.compile(r"[\W_]+")
SOURCES = {
    "uvw": ("CC-BY-SA-4.0", "https://vi.wikipedia.org/wiki/"),
    "kubernetes": ("CC-BY-4.0", "https://github.com/kubernetes/website/blob/"),
    "tatoeba": ("CC-BY-2.0-FR", "https://tatoeba.org/en/sentences/show/"),
    "vie1934": ("Public Domain", "https://github.com/BibleNLP/ebible/blob/"),
}


def digest_file(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def text_id(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_of(doc_id):
    bucket = int.from_bytes(hashlib.sha256(doc_id.encode()).digest()[:8], "big") % 100
    return "train" if bucket < 96 else "validation" if bucket < 98 else "test"


@lru_cache(maxsize=65536)
def lexical(token):
    return any(char.isalpha() for char in token)


def count_words(segmented):
    return sum(map(lexical, segmented.split()))


def key(text):
    return NON_WORD.sub(" ", unicodedata.normalize("NFC", text).casefold()).strip()


def sentence_hash(sentence):
    return hashlib.blake2b(key(sentence).encode(), digest_size=16).digest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n").encode()


def save_json(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
