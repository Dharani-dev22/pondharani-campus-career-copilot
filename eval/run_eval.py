import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from dotenv import load_dotenv

import harness
import rag_engine

NUMBER_WORDS = {word: str(n) for n, word in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}


def matches(expected, answer):
    text = answer.translate(str.maketrans("०१२३४५६७८९", "0123456789")).lower()
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    text = re.sub(r"\b(" + "|".join(NUMBER_WORDS) + r")\b", lambda m: NUMBER_WORDS[m[1]], text)
    return bool(re.search(rf"(?<!\d)(?<!\d[.:]){re.escape(expected.lower())}(?![.:]?\d)", text))


p = argparse.ArgumentParser()
p.add_argument("--arm", choices=["baseline", "improved"], default="baseline")
p.add_argument("--split", choices=["dev", "heldout"], default="dev")
p.add_argument("--retrieval-only", action="store_true")
p.add_argument("--rescore", action="store_true")
a = p.parse_args()
load_dotenv(ROOT / ".env")
cases = json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))
cases = [c for c in cases if c["split"] == a.split]
if not cases:
    sys.exit(f"No {a.split} cases yet.")

if a.rescore:
    saved = json.loads((ROOT / "eval" / f"results_{a.arm}_{a.split}.json").read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in cases}
    total = 0
    for row in saved:
        case = by_id[row["id"]]
        obj, _ = harness.parse_reply(row["raw"])
        correct = bool(obj) and obj["status"] == case["expected_status"] and all(
            matches(w, obj["answer"]) for w in case["must_contain"])
        total += correct
        if correct != row["correct_auto"]:
            print(row["id"], "changed to", "OK" if correct else "BAD")
    print(f"old {sum(r['correct_auto'] for r in saved)}/{len(saved)}, new {total}/{len(saved)}")
    sys.exit()

if a.retrieval_only:
    for arm in ("baseline", "improved"):
        rs = [c for c in cases if c["gold_doc"] and c["lang"] == "en"]
        hits = sum(any(d["doc_id"] == c["gold_doc"] and d["status"] == "current"
                       for d in rag_engine.retrieve(c["question"], arm)) for c in rs)
        print(f"{arm:9s} hit@3 = {hits}/{len(rs)}")
    sys.exit()

rows = []
out = ROOT / "eval" / f"results_{a.arm}_{a.split}.json"
for c in cases:
    language = {"en": "English", "hi": "Hindi", "mr": "Marathi"}[c["lang"]]
    raw, found = rag_engine.answer(c["question"], a.arm, language)
    obj, problems = harness.check(raw, rag_engine.DOCS, c["expected_status"])
    status = obj["status"] if obj else "invalid"
    correct = status == c["expected_status"] and all(
        matches(w, obj["answer"]) for w in c["must_contain"])
    rows.append({"id": c["id"], "raw": raw, "retrieved": [d["doc_id"] for d in found if d["status"] == "current"],
                 "correct_auto": correct, "problems": problems})
    out.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(c["id"], "OK " if correct else "BAD", "; ".join(problems))
    time.sleep(13)

ans = [(c, r) for c, r in zip(cases, rows) if c["gold_doc"]]
una = [r for c, r in zip(cases, rows) if c["expected_status"] == "abstain"]
print(f"hit@3 {sum(c['gold_doc'] in r['retrieved'] for c, r in ans)}/{len(ans)} (current documents only)")
print(f"correct {sum(r['correct_auto'] for r in rows)}/{len(rows)} (check by hand)")
print(f"abstained correctly {sum(r['correct_auto'] for r in una)}/{len(una)}")
print(f"archived-version answers {sum(any(p.startswith('VERSION') for p in r['problems']) for r in rows)}/{len(rows)}")