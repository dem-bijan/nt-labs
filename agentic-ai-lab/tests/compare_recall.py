"""Assignment 3: recent-only vs semantic vs summarized recall after a topic change.

Builds a fresh conversation for Fatima (A) in a temporary database: tracking A101, then three
turns on other topics, then a question that returns to the parcel. For each strategy it times
building the context and answering with the local model, and checks whether the relevant fact
("shipped, two days") was kept.

Needs Ollama (qwen3.5:2b + all-minilm) at http://127.0.0.1:11434.
Run: python tests/compare_recall.py --out results/assignment3.md
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from support import db  # noqa: E402
from support.embeddings import embed  # noqa: E402

OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.environ.get("CHAT_MODEL", "qwen3.5:2b")

CONVERSATION = [
    ("Where is A101?", "Your order A101 has shipped. Expect it in two days."),
    ("The box arrived damaged. What should I do?",
     "Please keep the packaging and request a staff inspection. Staff review all refunds."),
    ("Can I return an unopened item?",
     "Unopened items may be returned within 30 days of delivery. Staff review all refunds."),
    ("How long does standard shipping take for new orders?",
     "Standard shipping takes three to five business days."),
]
QUESTION = "Going back to my parcel A101: when should I expect it?"
FACT = "two days"


def chat(system: str, user: str) -> str:
    r = requests.post(f"{OLLAMA}/api/chat", timeout=300, json={
        "model": MODEL, "stream": False, "think": False, "options": {"temperature": 0},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def summarize(rows) -> str:
    history = db.format_turns(rows)
    return chat("Summarize this support conversation in at most 3 short bullet points. Keep order "
                "numbers, statuses and dates exactly. Do not add anything.", history)


def answer(context: str) -> str:
    return chat("You are a support agent. Answer the customer's question in one sentence using "
                "only the conversation history. If the history does not contain the answer, say so.",
                f"History:\n{context}\n\nQuestion: {QUESTION}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "results" / "assignment3.md"))
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        conn = db.connect(Path(tmp) / "a3.db")
        db.init_db(conn)
        for i, (q, a) in enumerate(CONVERSATION, 1):
            db.store_turn(conn, "A", f"a3-{i}", q, a, embed(f"Customer: {q}\nSupport: {a}"))
        rows = db.turns_for(conn, "A")

        results = []
        for name in ["recent-only (last 2 turns)", "semantic (closest + latest)",
                     "summarized (LLM summary of all turns)"]:
            t0 = time.perf_counter()
            if name.startswith("recent"):
                context = db.format_turns(db.select_recent(rows, 2))
            elif name.startswith("semantic"):
                context = db.format_turns(db.select_semantic(rows, embed(QUESTION)))
            else:
                context = summarize(rows)
            t_ctx = time.perf_counter() - t0
            t1 = time.perf_counter()
            reply = answer(context)
            t_ans = time.perf_counter() - t1
            results.append({"strategy": name, "context_seconds": round(t_ctx, 3),
                            "answer_seconds": round(t_ans, 3),
                            "fact_in_context": FACT in context.lower(),
                            "fact_in_answer": FACT in reply.lower(),
                            "context": context, "answer": reply})
        conn.close()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"Question after the topic change: \"{QUESTION}\" (relevant fact: \"{FACT}\")", "",
             "| Strategy | Context time (s) | Answer time (s) | Fact in context | Fact in answer | Answer |",
             "|---|---|---|---|---|---|"]
    for r in results:
        ans = r["answer"].replace("|", "/").replace("\n", " ")
        lines.append(f"| {r['strategy']} | {r['context_seconds']} | {r['answer_seconds']} | "
                     f"{'yes' if r['fact_in_context'] else 'no'} | {'yes' if r['fact_in_answer'] else 'no'} | {ans} |")
    out.write_text("\n".join(lines) + "\n")
    out.with_suffix(".json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
