"""Веб-сервер. Іске қосу: python src/server.py  (немесе start.bat екі рет басу)."""
import csv, io, json, os, socket, sys, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import db

WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
MODEL, METRICS = M.train()
MAX_BODY = 1_000_000   # 1 МБ-тан үлкен сұрауды қабылдамау (DoS-тан қорғау)
MAX_CSV_ROWS = 500


def parse_values(d):
    vals = []
    for key, name, lo, hi, _d, _u in M.FEATURES:
        try:
            v = float(d[key])
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"'{name}' өрісі дұрыс емес")
        if not lo <= v <= hi:
            raise ValueError(f"'{name}' {lo}–{hi} аралығында болуы керек")
        vals.append(v)
    return vals


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self):
        n = int(self.headers.get("Content-Length", 0))
        if n > MAX_BODY:
            raise ValueError("Сұрау тым үлкен (максимум 1 МБ)")
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(WEB, "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if self.path == "/api/info":
            feats = [dict(zip(("key", "name", "min", "max", "default", "unit"), f)) for f in M.FEATURES]
            return self._send(200, {"features": feats, "metrics": METRICS,
                                    "weights": dict(zip(M.KEYS, [round(w, 3) for w in MODEL.w]))})
        if self.path == "/api/history":
            return self._send(200, db.last(30))
        self._send(404, {"error": "Табылмады"})

    def do_POST(self):
        try:
            if self.path == "/api/predict":
                d = self._json()
                vals = parse_values(d)
                res = M.predict_all(MODEL, vals)
                student = (d.get("student") or "Аты көрсетілмеген").strip()[:60]
                db.add(student, dict(zip(M.KEYS, vals)), res["score"], res["grade"]["letter"])
                return self._send(200, res)
            if self.path == "/api/batch":  # CSV: student,attendance,study_hours,prev_score,homework,midterm
                text = self._json().get("csv", "")
                out = []
                for row in csv.DictReader(io.StringIO(text)):
                    if len(out) >= MAX_CSV_ROWS:
                        raise ValueError(f"CSV-де {MAX_CSV_ROWS} жолдан артық болмауы керек")
                    vals = parse_values(row)
                    r = M.predict_all(MODEL, vals)
                    name = (row.get("student") or "").strip() or f"#{len(out) + 1}"
                    db.add(name, dict(zip(M.KEYS, vals)), r["score"], r["grade"]["letter"])
                    out.append({"student": name, "score": r["score"], "letter": r["grade"]["letter"],
                                "risk": r["risk"]})
                return self._send(200, out)
            if self.path == "/api/clear":
                db.clear()
                return self._send(200, {"ok": True})
        except ValueError as e:
            return self._send(400, {"error": str(e)})
        except Exception as e:  # noqa
            return self._send(500, {"error": f"Қате: {e}"})
        self._send(404, {"error": "Табылмады"})


def free_port(start=8000):
    for p in range(start, start + 50):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    return start


def main():
    db.init_university()
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("=" * 50)
    print(" Студент бағасын болжау жүйесі іске қосылды")
    print(f" Мекенжай: {url}")
    print(f" Модель дәлдігі: R² = {METRICS['r2']:.3f}, MAE = {METRICS['mae']:.2f} балл")
    print(" Тоқтату үшін осы терезені жабыңыз (Ctrl+C)")
    print("=" * 50)
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
