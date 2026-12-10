"""A fake chat-completions server for testing Chapter 5 code without a real model.

It answers each claim email with that claim's correct fields, except that the first
time it sees claim C03 it invents a policy number, so the grounding check and the
retry in Listing 5.10 can be exercised.

Run:  python tests/fake_llm_server.py   (serves http://127.0.0.1:8765/v1)
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAIMS = [json.loads(line) for line in open(ROOT / "data" / "claims" / "claims.jsonl",
                                             encoding="utf-8")]
seen = set()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        user = body["messages"][-1]["content"]
        claim = next((c for c in CLAIMS if user.startswith(c["email"])), None)
        if claim is None:  # not a claim email: give a fixed plain-text answer
            content = "This is a fake reply from the test server."
        else:
            gold = dict(claim["gold"])
            if claim["id"] == "C03" and "C03" not in seen:
                seen.add("C03")
                gold["policy_number"] = "LI-TRV-450000"  # an invented number
            content = json.dumps(gold)
        reply = {"choices": [{"message": {"role": "assistant", "content": content}}],
                 "usage": {"prompt_tokens": len(user.split()) + 300,
                           "completion_tokens": 40}}
        data = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):  # keep test output quiet
        pass


def start(port=8765):
    server = HTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


if __name__ == "__main__":
    print("Serving on http://127.0.0.1:8765/v1 (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
