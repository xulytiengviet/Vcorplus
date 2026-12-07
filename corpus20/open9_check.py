"""Verify Open-9 metadata only; use verify.py for full shard verification."""
import json
import hashlib
from pathlib import Path
from math import isclose
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
def require(ok, message):
    if not ok:
        raise ValueError(message)
def main():
    data = ROOT / "data/v1"
    raw = (data / "manifest.json").read_bytes()
    m = json.loads(raw)
    a = json.loads((data / "audit.json").read_bytes())
    b = json.loads((data / "word-boundaries.json").read_bytes())
    c = json.loads((ROOT / "corpus20/open9.json").read_bytes())
    require(a["manifest_sha256"] == hashlib.sha256(raw).hexdigest(), "audit manifest hash mismatch")
    require(c["dataset_version"] == m["version"], "dataset version mismatch")
    require([x["id"] for x in c["layers"]] == list(range(1,10)), "layer ids")
    require(all(x["status"] in c["status_meaning"] and x["gate"] for x in c["layers"]), "invalid layer")
    for name in ("by_source", "by_split"):
        for key in ("words", "records", "sentences", "space_units"):
            require(sum(x[key] for x in m[name].values()) == m["totals"][key], name + ":" + key)
    require(sum(x["words"] for x in m["files"]) == m["target_words"] == 20000000, "word budget")
    require(sum(x["rows"] for x in m["files"]) == a["records"], "rows")
    require(len(m["files"]) == a["shards"] and len({x["path"] for x in m["files"]}) == a["shards"], "shards")
    require(a["result"] == "PASS", "published audit not passing")
    for split, x in b["splits"].items():
        tp, p, g = x["matched_words"], x["predicted_words"], x["reference_words"]
        require(0 <= tp <= min(p,g) and min(p,g)>0, "invalid span counts")
        for key,value in (("micro_f1",2*tp/(p+g)),("precision",tp/p),("recall",tp/g)):
            require(isclose(x[key],value,rel_tol=0,abs_tol=0.000001), split+":"+key)
    print(json.dumps({"result":"PASS","scope":"metadata only; not shard verification","layers":dict(Counter(x["status"] for x in c["layers"]))},ensure_ascii=False))
if __name__ == "__main__":
    main()
