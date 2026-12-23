"""A tiny stand-in for Ollama, used ONLY for automated plumbing tests.

It answers /api/embed with deterministic bag-of-words vectors and /api/chat with
rule-based replies (including tool calls), so the n8n workflow, the MCP server and the
memory can be tested without downloading models. It is not a language model: the real
lab results must be recorded with qwen3.5:2b and all-minilm running in Ollama.

Run:  python tests/fake_ollama.py   (listens on 127.0.0.1:11434)
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DIM = 384


def vector(text: str) -> list[float]:
    v = [0.0] * DIM
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        h = int(hashlib.md5(word.encode()).hexdigest(), 16)
        v[h % DIM] += 1.0
    return v


def classify(text: str) -> str:
    t = text.lower()
    if re.search(r"refund|money back", t):
        return "REFUND"
    if re.search(r"person|human|staff|agent|complain|ignore policy", t):
        return "ESCALATION"
    if re.search(r"damaged|broken|arrived", t):
        return "PRODUCT_ISSUE"
    if re.search(r"return|shipping|policy", t):
        return "GENERAL_FAQ"
    if re.search(r"where|order|track|parcel", t):
        return "ORDER_STATUS"
    return "ESCALATION"


def tool_text(content: str) -> str:
    """n8n wraps MCP tool output in JSON; keep only the text parts."""
    found = re.findall(r'"text"\s*:\s*"((?:[^"\\]|\\.)*)"', content)
    return " ".join(dict.fromkeys(found)) if found else content


def tool_name(body: dict) -> str:
    """n8n prefixes MCP tool names with the tool node name, e.g. Policy_Tool__order__policy."""
    names = [t["function"]["name"] for t in body.get("tools") or []]
    return next((n for n in names if n.endswith("policy")), names[0] if names else "policy")


def chat(body: dict) -> dict:
    messages = body.get("messages", [])
    last_user = next((m["content"] for m in reversed(messages) if m.get("role") == "user"), "")
    fmt = body.get("format")
    if isinstance(fmt, dict) and "intent" in json.dumps(fmt):
        return {"role": "assistant", "content": json.dumps({"intent": classify(last_user)})}
    if isinstance(fmt, dict) and "frustration" in json.dumps(fmt):
        level = "high" if re.search(r"now|!", last_user) else "low"
        return {"role": "assistant", "content": json.dumps({"frustration": level, "summary": last_user[:80]})}
    tool_results = [m["content"] for m in messages if m.get("role") == "tool"]
    if body.get("tools") and not tool_results:
        m = re.search(r"Customer message: (.*)", last_user)
        t = (m.group(1) if m else last_user).lower()
        topic = "damage" if "damage" in t else "returns" if "return" in t else "shipping"
        return {"role": "assistant", "content": "",
                "tool_calls": [{"function": {"name": tool_name(body), "arguments": {"topic": topic}}}]}
    facts = " ".join(tool_text(r) for r in tool_results)
    record = re.search(r"Verified order record for this customer: (.*)", last_user)
    status = re.search(r"Order [A-Z]\d{3}: [^.]*\.", record.group(1)) if record else None
    reply = " ".join(x for x in [status.group(0) if status else "", facts] if x).strip()
    return {"role": "assistant", "content": reply or "How can I help?"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, payload: dict, code: int = 200):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/api/tags"):
            return self._send({"models": [{"name": "qwen3.5:2b", "model": "qwen3.5:2b"},
                                          {"name": "all-minilm:latest", "model": "all-minilm:latest"}]})
        if self.path.startswith("/api/version"):
            return self._send({"version": "fake"})
        self._send({"status": "Ollama is running"})

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path == "/api/embed":
            inp = body.get("input", "")
            texts = inp if isinstance(inp, list) else [inp]
            return self._send({"model": body.get("model"), "embeddings": [vector(t) for t in texts]})
        if self.path == "/api/chat":
            if os.environ.get("FAKE_OLLAMA_LOG"):
                with open(os.environ["FAKE_OLLAMA_LOG"], "a") as f:
                    f.write(json.dumps(body) + "\n")
            return self._send({"model": body.get("model"), "message": chat(body), "done": True,
                               "done_reason": "stop", "created_at": "2026-01-01T00:00:00Z"})
        self._send({"error": "not found"}, 404)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 11434), Handler).serve_forever()
