"""Compare the first and second local TrustMeBro generations.

Run from any directory with the Python used by TrustMeBro-2:

    .venv/Scripts/python compare.py [--old-only] [--new-only]

The two model imports run in separate processes so their ``net`` and ``infer``
modules cannot collide.  No network access or external inference API is used.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = (HERE / "parent").resolve()
NEW = HERE
STYLES = ["学术", "哲学", "经济", "科学", "纯荒诞"]
TOPICS = {
    "zh": ["量子奶茶", "红绿灯的退休金", "海底邮局", "无重力菜市场", "失眠的长颈鹿"],
    "en": ["a quantum milkshake", "the underwater post office",
           "the glass parliament", "a migratory armchair",
           "the invisible farmers' market"],
}
ENDPOINTS = [(0, 0), (100, 0), (0, 100), (100, 100)]
DRIVER = r'''
import json, sys
sys.path.insert(0, '.')
from infer import generate
items=json.load(sys.stdin)
out=[]
for x in items:
    t=generate(topic=x['topic'], style=x['style'], lang=x['lang'],
               length=6, absurd=x['absurd'], conflict=x['conflict'],
               temperature=0.85, seed=x['seed'])
    out.append(dict(text=t['text'], seconds=t.get('seconds'), tokens=t.get('tokens')))
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
'''


def python_exe(root: Path) -> Path:
    candidates = [root / ".venv" / "Scripts" / "python.exe",
                  root / ".venv" / "bin" / "python"]
    return next((p for p in candidates if p.is_file()), Path(sys.executable))


def model_ready(root: Path) -> bool:
    return all((root / name).is_file()
               for name in ("model.npz", "config.json", "vocab.json", "infer.py"))


def requests() -> list[dict]:
    jobs = []
    for lang in ("zh", "en"):
        for topic_index, topic in enumerate(TOPICS[lang]):
            for style_index, style in enumerate(STYLES):
                for endpoint_index, (absurd, conflict) in enumerate(ENDPOINTS):
                    seed = 270_000 + (0 if lang == "zh" else 100_000) + topic_index * 1000 + style_index * 10 + endpoint_index
                    jobs.append(dict(lang=lang, topic=topic, style=style,
                                     absurd=absurd, conflict=conflict, seed=seed))
    return jobs


def run_model(label: str, root: Path, jobs: list[dict]) -> list[dict]:
    command = [str(python_exe(root)), "-X", "utf8", "-c", DRIVER]
    start = time.perf_counter()
    proc = subprocess.run(command, cwd=root, input=json.dumps(jobs, ensure_ascii=False),
                          text=True, encoding="utf-8", capture_output=True,
                          timeout=600)
    wall = time.perf_counter() - start
    if proc.returncode:
        raise RuntimeError(f"{label} subprocess failed ({proc.returncode}):\n{proc.stderr[-4000:]}")
    try:
        results = json.loads(proc.stdout.strip().splitlines()[-1])
    except (json.JSONDecodeError, IndexError) as exc:
        raise RuntimeError(f"{label} returned invalid JSON:\n{proc.stdout[-1500:]}\n{proc.stderr[-1500:]}") from exc
    if len(results) != len(jobs):
        raise RuntimeError(f"{label} returned {len(results)} samples for {len(jobs)} requests")
    for job, result in zip(jobs, results):
        result.update(job)
        result["model"] = label
    total = sum(float(x.get("seconds") or 0) for x in results)
    print(f"{label}: {len(results)} articles, subprocess wall {wall:.2f}s, reported inference {total:.2f}s")
    return results


def split_sentences(text: str, lang: str) -> list[str]:
    pattern = r"(?<=[。！？])" if lang == "zh" else r"(?<=[.!?])"
    return [s.strip() for s in re.split(pattern, text.strip()) if s.strip()]


def train_sentences(root: Path, lang: str) -> set[str]:
    train_path = root / "data" / "train.jsonl"
    found: set[str] = set()
    if not train_path.is_file():
        raise FileNotFoundError(f"Missing training data: {train_path}")
    end = "。" if lang == "zh" else "."
    with train_path.open(encoding="utf-8") as stream:
        for raw in stream:
            if not raw.strip():
                continue
            row = json.loads(raw)
            if row.get("lang", "zh") != lang:
                continue
            tokens = row.get("tokens")
            if isinstance(tokens, list):
                text = "".join(tokens)
            else:
                text = row.get("text", "")
            # A second-generation record can contain a paragraph. Split it
            # into its sentence targets before building exact-hit coverage.
            found.update(normalize_topic(s, row.get("topic", ""))
                         for s in split_sentences(text, lang))
    if root == NEW:
        for line in (root / 'variation/train.jsonl').read_text('utf8').splitlines():
            record=json.loads(line)
            if record['lang']==lang:
                found.update(''.join(part) for part in record['parts'])
        found.update(train_sentences(OLD,lang))
    return {x for x in found if x}


def normalize_topic(text: str, topic: str) -> str:
    return text.replace(topic, "<主题>") if topic else text


def words(text: str, lang: str) -> list[str]:
    if lang == "zh":
        return re.findall(r"[\u3400-\u9fff]|[a-z0-9]+", text.lower())
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())


def punctuation_ok(sentence: str, lang: str) -> bool:
    if not sentence or sentence != sentence.strip():
        return False
    end = "。" if lang == "zh" else "."
    if not sentence.endswith(end):
        return False
    if re.search(r"[。！？!?]{2,}|[，,]\s*[。！？!.?]", sentence):
        return False
    if lang == "zh":
        return not re.search(r"\s+[，。！？]|[，。！？]\s", sentence)
    if re.search(r"\s+[,.!?;:]|[,.!?;:](?=\S)", sentence):
        return False
    return True


def ngram_repetition(articles: list[list[str]], lang: str, n: int) -> float:
    total = repeated = 0
    for sentences in articles:
        seen: set[tuple[str, ...]] = set()
        for sentence in sentences:
            seq = words(sentence.replace("<主题>", " topic "), lang)
            grams = [tuple(seq[i:i+n]) for i in range(max(0, len(seq)-n+1))]
            repeated += len(grams) - len(set(grams)-seen)
            total += len(grams)
            seen.update(grams)
    return repeated / total if total else 0.0


def summarize(records: list[dict], root: Path, lang: str) -> dict:
    selected = [r for r in records if r["lang"] == lang]
    seen_train = train_sentences(root, lang)
    article_sents: list[list[str]] = []
    all_norm: list[str] = []
    total_sentences = exact_hits = topic_sentence_hits = topic_occurrences = 0
    openers = opener_hits = punctuation_pass = 0
    sentence_seconds: list[float] = []
    article_dupes = article_total = 0
    for record in selected:
        text = record["text"]
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        sentences = split_sentences(text, lang)
        article_sents.append(sentences)
        topic = record["topic"]
        norms = [normalize_topic(s, topic) for s in sentences]
        all_norm.extend(norms)
        total_sentences += len(sentences)
        topic_occurrences += sum(s.count(topic) for s in sentences)
        topic_sentence_hits += sum(topic in s for s in sentences)
        for paragraph in paragraphs:
            p_sentences = split_sentences(paragraph, lang)
            if p_sentences:
                openers += 1
                opener_hits += topic in p_sentences[0]
        exact_hits += sum(normalize_topic(s, topic) in seen_train for s in sentences)
        punctuation_pass += sum(punctuation_ok(s, lang) for s in sentences)
        sentence_seconds.append(float(record.get("seconds") or 0))
        article_dupes += len(norms) - len(set(norms))
        article_total += len(norms)
    frequency = Counter(all_norm)
    duplicate_sentences = sum(n - 1 for n in frequency.values() if n > 1)
    return {
        "articles": len(selected),
        "sentences": total_sentences,
        "topic_occurrences_per_sentence": round(topic_occurrences / total_sentences, 4) if total_sentences else None,
        "sentences_with_topic_rate": round(topic_sentence_hits / total_sentences, 4) if total_sentences else None,
        "paragraph_openers_with_topic_rate": round(opener_hits / openers, 4) if openers else None,
        "punctuation_boundary_pass_rate": round(punctuation_pass / total_sentences, 4) if total_sentences else None,
        "within_article_exact_sentence_repeat_rate": round(article_dupes / article_total, 4) if article_total else None,
        "across_corpus_exact_sentence_repeat_rate": round(duplicate_sentences / total_sentences, 4) if total_sentences else None,
        "within_article_repeated_2gram_rate": round(ngram_repetition(article_sents, lang, 2), 4),
        "within_article_repeated_3gram_rate": round(ngram_repetition(article_sents, lang, 3), 4),
        "training_sentence_exact_hit_rate": round(exact_hits / total_sentences, 4) if total_sentences else None,
        "training_sentence_types": len(seen_train),
        "mean_reported_inference_seconds_per_article": round(sum(sentence_seconds) / len(sentence_seconds), 5) if sentence_seconds else None,
        "mean_sentences_per_article": round(total_sentences / len(selected), 3) if selected else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--old-only", action="store_true", help="Only run ../TrustMeBro")
    mode.add_argument("--new-only", action="store_true", help="Only run this directory")
    args = parser.parse_args()
    jobs = requests()
    models = []
    if not args.new_only:
        if not model_ready(OLD):
            raise SystemExit(f"First-generation model is incomplete: {OLD}")
        models.append(("generation-1", OLD))
    if not args.old_only:
        if model_ready(NEW):
            models.append(("generation-2", NEW))
        elif args.new_only:
            raise SystemExit(f"Second-generation model is not ready: {NEW}")
        else:
            print("Generation 2 weights are not ready. Running the generation 1 baseline only.")
    output = []
    for label, root in models:
        output.extend(run_model(label, root, jobs))
    metrics = {}
    for label, root in models:
        metrics[label] = {lang: summarize(output_for(label, output), root, lang)
                          for lang in ("zh", "en")}
    bundle = {
        "protocol": "fixed matched prompts, 5 topics x 5 styles x 4 control endpoints, 6 sentences, temperature 0.85",
        "requests_per_model": len(jobs),
        "topics": TOPICS,
        "styles": STYLES,
        "endpoints_absurd_conflict": ENDPOINTS,
        "models_included": [name for name, _ in models],
        "metrics": metrics,
    }
    (HERE / "comparisons.json").write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    with (HERE / "comparisons.jsonl").open("w", encoding="utf-8") as stream:
        for item in output:
            stream.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"Saved {HERE / 'comparisons.json'} and {HERE / 'comparisons.jsonl'}")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    return 0


def output_for(label: str, records: list[dict]) -> list[dict]:
    return [r for r in records if r["model"] == label]


if __name__ == "__main__":
    raise SystemExit(main())

