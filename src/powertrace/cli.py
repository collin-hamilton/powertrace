from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .analysis import analyze, capture_transients, classify
from .simulator import PROFILES, generate


def result(profile: str) -> dict[str, object]:
    samples = generate(profile)
    metrics = analyze(samples)
    transients = capture_transients(samples, threshold_a=4.0)
    return {
        "profile": profile,
        "metrics": metrics.to_dict(),
        "condition": classify(metrics),
        "transient_count": len(transients),
        "series": [
            {"t": sample.timestamp, "voltage": sample.voltage, "current": sample.current}
            for sample in samples[::4]
        ],
    }


class Handler(BaseHTTPRequestHandler):
    web_root = Path.cwd() / "web"

    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith("/api/run"):
            query = self.path.partition("?")[2]
            profile = next((part.split("=", 1)[1] for part in query.split("&") if part.startswith("profile=")), "normal")
            if profile not in PROFILES:
                self.send_error(400, "unknown profile")
                return
            self._send(json.dumps(result(profile)).encode(), "application/json")
            return
        path = self.web_root / "index.html"
        if not path.exists():
            self.send_error(404, "run from the repository root")
            return
        self._send(path.read_bytes(), "text/html; charset=utf-8")

    def _send(self, body: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    parser = argparse.ArgumentParser(description="analyze a low-voltage load profile")
    subparsers = parser.add_subparsers(dest="command", required=True)
    simulate = subparsers.add_parser("simulate")
    simulate.add_argument("--profile", choices=sorted(PROFILES), default="normal")
    serve = subparsers.add_parser("serve")
    serve.add_argument("--port", type=int, default=8045)
    args = parser.parse_args()
    if args.command == "simulate":
        print(json.dumps(result(args.profile), indent=2))
        return
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"powertrace: http://127.0.0.1:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

